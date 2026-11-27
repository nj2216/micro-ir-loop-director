#pragma once

#include <string>
#include <vector>
#include <memory>
#include <unordered_map>
#include <fstream>
#include <sstream>
#include <chrono>
#include <iostream>
#include <cstdlib>
#include <onnxruntime_cxx_api.h>

#include "CanonicalIRExtractor.h"

namespace laya {

struct RLCDDirective {
  unsigned VectorWidth = 1;      // VF: 1, 2, 4, 8
  unsigned InterleaveCount = 1; // IF: 1, 2, 4
  unsigned UnrollCount = 1;     // UF: 1, 2, 4, 8
  bool TailFold = false;        // TF: false, true
  double Confidence = 0.0;      // Calibrated joint probability P(S(a) > 1.05)
  double LatencyMs = 0.0;
  bool ShouldAbstain = true;
};

class ModernBERTRLCDTokenizer {
  std::unordered_map<std::string, int64_t> vocab;
  int64_t pad_id = 50283;
  int64_t unk_id = 50280;
  int64_t cls_id = 50281;
  int64_t sep_id = 50282;
  bool loaded = false;

public:
  ModernBERTRLCDTokenizer() = default;

  bool load(const std::string &vocab_json_path) {
    std::ifstream f(vocab_json_path);
    if (!f.is_open()) return false;

    std::stringstream buffer;
    buffer << f.rdbuf();
    std::string content = buffer.str();

    // Fast parser for {"token": id, ...}
    size_t pos = 0;
    while ((pos = content.find('"', pos)) != std::string::npos) {
      size_t end_key = content.find('"', pos + 1);
      if (end_key == std::string::npos) break;
      std::string key = content.substr(pos + 1, end_key - pos - 1);

      size_t colon = content.find(':', end_key);
      if (colon == std::string::npos) break;

      size_t val_start = content.find_first_of("0123456789", colon);
      if (val_start == std::string::npos) break;
      size_t val_end = content.find_first_not_of("0123456789", val_start);

      int64_t id = std::stoll(content.substr(val_start, val_end - val_start));
      vocab[key] = id;
      pos = val_end;
    }

    if (vocab.count("<pad>")) pad_id = vocab["<pad>"];
    if (vocab.count("<unk>")) unk_id = vocab["<unk>"];
    if (vocab.count("<cls>")) cls_id = vocab["<cls>"];
    if (vocab.count("<sep>")) sep_id = vocab["<sep>"];

    loaded = !vocab.empty();
    return loaded;
  }

  bool isLoaded() const { return loaded; }

  void encode(const std::vector<std::string> &tokens, size_t max_len,
              std::vector<int64_t> &out_ids, std::vector<int64_t> &out_mask) const {
    out_ids.clear();
    out_mask.clear();

    out_ids.push_back(cls_id);
    for (const auto &t : tokens) {
      if (out_ids.size() >= max_len - 1) break;
      auto it = vocab.find(t);
      if (it != vocab.end()) {
        out_ids.push_back(it->second);
      } else {
        // Try lowercase
        std::string lower_t = t;
        for (char &c : lower_t) c = std::tolower(c);
        auto it_low = vocab.find(lower_t);
        if (it_low != vocab.end()) {
          out_ids.push_back(it_low->second);
        } else {
          out_ids.push_back(unk_id);
        }
      }
    }
    out_ids.push_back(sep_id);

    size_t actual_len = out_ids.size();
    out_mask.assign(actual_len, 1);

    while (out_ids.size() < max_len) {
      out_ids.push_back(pad_id);
      out_mask.push_back(0);
    }
  }
};

class RLCDEngineClient {
  Ort::Env env;
  Ort::SessionOptions session_options;
  std::unique_ptr<Ort::Session> session;
  ModernBERTRLCDTokenizer tokenizer;
  bool ready = false;
  double confidence_gate = 0.80;

public:
  RLCDEngineClient() : env(ORT_LOGGING_LEVEL_WARNING, "ModernBERTRLCD") {
    session_options.SetIntraOpNumThreads(1);
    session_options.SetInterOpNumThreads(1);
    const char *gate_env = std::getenv("MICRO_IR_LOOP_DIRECTOR_CONFIDENCE_GATE");
    if (gate_env) {
      confidence_gate = std::atof(gate_env);
    }
  }

  bool init(const std::string &model_path, const std::string &vocab_path) {
    if (!tokenizer.load(vocab_path)) {
      return false;
    }
    try {
      session = std::make_unique<Ort::Session>(env, model_path.c_str(), session_options);
      ready = true;
      return true;
    } catch (...) {
      ready = false;
      return false;
    }
  }

  bool isReady() const { return ready; }
  double getConfidenceGate() const { return confidence_gate; }
  void setConfidenceGate(double gate) { confidence_gate = gate; }

  RLCDDirective predict(const std::vector<std::string> &tokens) {
    RLCDDirective dir;
    if (!ready) {
      dir.ShouldAbstain = true;
      return dir;
    }

    auto t_start = std::chrono::high_resolution_clock::now();

    const size_t seq_len = 64;
    std::vector<int64_t> input_ids, attn_mask;
    tokenizer.encode(tokens, seq_len, input_ids, attn_mask);

    Ort::MemoryInfo mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    std::vector<int64_t> shape = {1, (int64_t)seq_len};

    Ort::Value in_ids = Ort::Value::CreateTensor<int64_t>(
        mem_info, input_ids.data(), input_ids.size(), shape.data(), shape.size());
    Ort::Value in_mask = Ort::Value::CreateTensor<int64_t>(
        mem_info, attn_mask.data(), attn_mask.size(), shape.data(), shape.size());

    const char *input_names[] = {"input_ids", "attention_mask"};
    const char *output_names[] = {"best_actions", "confidence"};
    std::vector<Ort::Value> inputs;
    inputs.push_back(std::move(in_ids));
    inputs.push_back(std::move(in_mask));

    try {
      auto outputs = session->Run(Ort::RunOptions{nullptr}, input_names, inputs.data(), inputs.size(), output_names, 2);

      int64_t *actions = outputs[0].GetTensorMutableData<int64_t>();
      float *conf_ptr = outputs[1].GetTensorMutableData<float>();

      dir.VectorWidth = static_cast<unsigned>(actions[0]);
      dir.InterleaveCount = static_cast<unsigned>(actions[1]);
      dir.UnrollCount = static_cast<unsigned>(actions[2]);
      dir.TailFold = (actions[3] != 0);
      dir.Confidence = static_cast<double>(conf_ptr[0]);

      auto t_end = std::chrono::high_resolution_clock::now();
      dir.LatencyMs = std::chrono::duration<double, std::milli>(t_end - t_start).count();

      // Calibrated Abstention Gate:
      // If Confidence < gate, ABSTAIN (return ShouldAbstain = true)
      dir.ShouldAbstain = (dir.Confidence < confidence_gate);
    } catch (...) {
      dir.ShouldAbstain = true;
    }

    return dir;
  }
};

} // namespace laya

