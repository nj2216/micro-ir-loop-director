#pragma once

#include <string>
#include <vector>
#include <memory>
#include <cmath>
#include <algorithm>
#include <chrono>
#include <iostream>
#include <fstream>
#include <sstream>
#include <cstring>
#include <unistd.h>
#include <sys/socket.h>
#include <sys/un.h>

#include <onnxruntime_cxx_api.h>
#include "MicroIRLoopDirectorTokenizer.h"

struct OptimizationDirective {
  unsigned VectorWidth;    // 1, 2, 4, 8
  unsigned InterleaveCount; // 1, 2, 4
  unsigned UnrollCount;     // 1, 2, 4, 8
  bool TailFolded;          // true for masked tail-folding
  double Confidence;
  bool ShouldApply;
  bool IsSafeguard;         // true if explicitly enforcing scalar safeguard
  bool TailFoldApplied;     // explicit decoupled boolean for masked tail folding
};

struct DirectorFactSheet {
  std::string ManifestText;
  std::string FunctionName;
  unsigned NestDepth;
  bool IsInnermost;
  std::string AccessStride;
  unsigned InstructionCount;
  int64_t TripCount;
  unsigned TripMultiple;
  unsigned FlopCount;
  unsigned IntOpCount;
  unsigned MemoryLoads;
  unsigned MemoryStores;
  unsigned MemoryBytes;
  unsigned HeaderPhiCount;
  float OperationalIntensity;
  bool HasNeighborOffsets;
  bool IsReduction;
  bool IsDynamicTrip;
  bool IsDoublePrecision;
  unsigned VectorBitWidth;
  unsigned NumberOfVectorRegisters;
  bool SupportsScalableVectors;
  std::string TargetArch;
};

static inline std::string escapeJsonString(const std::string &s) {
  std::ostringstream o;
  for (char c : s) {
    if (c == '"') o << "\\\"";
    else if (c == '\\') o << "\\\\";
    else if (c == '\n') o << "\\n";
    else if (c == '\r') o << "\\r";
    else if (c == '\t') o << "\\t";
    else o << c;
  }
  return o.str();
}

class NativeDirectorEngine {
  Ort::Env env;
  Ort::SessionOptions session_options;
  std::unique_ptr<Ort::Session> session;
  MicroIRLoopDirectorBPETokenizer tokenizer;
  bool ready = false;

public:
  NativeDirectorEngine() : env(ORT_LOGGING_LEVEL_WARNING, "MicroIRLoopDirectorDirectorNative") {
    session_options.SetIntraOpNumThreads(4);
  }

  bool init(const std::string &model_path, const std::string &vocab_path, const std::string &merges_path) {
    if (!tokenizer.load(vocab_path, merges_path)) {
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

  OptimizationDirective predict(const DirectorFactSheet &F) {
    if (!ready) {
      return {1, 1, 1, false, 0.0, false, false, false};
    }

    auto t_start = std::chrono::high_resolution_clock::now();

    std::vector<int64_t> ids = tokenizer.encode(F.ManifestText, 192);
    size_t seq_len = ids.size();
    std::vector<int64_t> mask(seq_len, 1);
    std::vector<int64_t> shape = {1, (int64_t)seq_len};

    Ort::MemoryInfo mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    Ort::Value in_ids = Ort::Value::CreateTensor<int64_t>(mem_info, ids.data(), ids.size(), shape.data(), shape.size());
    Ort::Value in_mask = Ort::Value::CreateTensor<int64_t>(mem_info, mask.data(), mask.size(), shape.data(), shape.size());

    const char* input_names[] = {"input_ids", "attention_mask"};
    const char* output_names[] = {"vf_logits", "if_logits", "uf_logits", "tf_logits"};
    std::vector<Ort::Value> inputs;
    inputs.push_back(std::move(in_ids));
    inputs.push_back(std::move(in_mask));

    auto outputs = session->Run(Ort::RunOptions{nullptr}, input_names, inputs.data(), inputs.size(), output_names, 4);

    float* vf_logits = outputs[0].GetTensorMutableData<float>();
    float* if_logits = outputs[1].GetTensorMutableData<float>();
    float* uf_logits = outputs[2].GetTensorMutableData<float>();
    float* tf_logits = outputs[3].GetTensorMutableData<float>();

    // Hardware vector width masking
    if (F.VectorBitWidth < 512 && F.TargetArch.find("riscv") == std::string::npos) {
      vf_logits[3] -= 15.0f; // VF=8 illegal on 256-bit AVX2
    }

    const unsigned VF_MAP[] = {1, 2, 4, 8};
    const unsigned IF_MAP[] = {1, 2, 4};
    const unsigned UF_MAP[] = {1, 2, 4, 8};

    int pred_vf_idx = std::max_element(vf_logits, vf_logits + 4) - vf_logits;
    int pred_if_idx = std::max_element(if_logits, if_logits + 3) - if_logits;
    int pred_uf_idx = std::max_element(uf_logits, uf_logits + 4) - uf_logits;
    int pred_tf_idx = std::max_element(tf_logits, tf_logits + 2) - tf_logits;

    unsigned pred_vf = VF_MAP[pred_vf_idx];
    unsigned pred_if = IF_MAP[pred_if_idx];
    unsigned pred_uf = UF_MAP[pred_uf_idx];
    bool pred_tf = (pred_tf_idx == 1);

    // Joint temperature-scaled confidence over VF, IF, UF, and TF.
    const char *temp_env = std::getenv("MICRO_IR_LOOP_DIRECTOR_JOINT_TEMPERATURE");
    double temperature = temp_env ? std::atof(temp_env) : 1.0;
    if (!(temperature > 0.0) || !std::isfinite(temperature)) {
      temperature = 1.0;
    }

    auto joint_term = [&](const float *logits, int selected, int count) {
      float max_l = logits[selected] / static_cast<float>(temperature);
      float sum_exp = 0.0f;
      for (int i = 0; i < count; ++i) {
        float scaled = logits[i] / static_cast<float>(temperature);
        max_l = std::max(max_l, scaled);
      }
      for (int i = 0; i < count; ++i) {
        float scaled = logits[i] / static_cast<float>(temperature);
        sum_exp += std::exp(scaled - max_l);
      }
      float selected_scaled = logits[selected] / static_cast<float>(temperature);
      return std::exp(selected_scaled - max_l) / sum_exp;
    };

    double conf =
        joint_term(vf_logits, pred_vf_idx, 4) *
        joint_term(if_logits, pred_if_idx, 3) *
        joint_term(uf_logits, pred_uf_idx, 4) *
        joint_term(tf_logits, pred_tf_idx, 2);

    bool zero_flop_violation = (F.FlopCount == 0 && (pred_vf > 1 || pred_if > 1 || pred_uf > 1));
    bool stencil_safeguard =
        F.HasNeighborOffsets ||
        F.ManifestText.find("Stencil Neighbor Access: True") != std::string::npos ||
        F.ManifestText.find("Memory-Bandwidth Stencil") != std::string::npos;

    bool applied = true;
    bool tf_applied = pred_tf;

    if (zero_flop_violation || stencil_safeguard) {
      pred_vf = 1; pred_if = 1; pred_uf = 1; pred_tf = false; tf_applied = false;
      applied = false;
    }

    auto t_end = std::chrono::high_resolution_clock::now();
    double lat_ms = std::chrono::duration<double, std::milli>(t_end - t_start).count();

    const char *env_verbose = std::getenv("DIRECTOR_VERBOSE");
    if (env_verbose && std::atoi(env_verbose) != 0) {
      std::cerr << "[MICRO_IR_LOOP_DIRECTOR_DIRECTOR_CPP] In-process inference: VF=" << pred_vf
                << " IF=" << pred_if << " UF=" << pred_uf << " TF=" << (pred_tf ? 1 : 0)
                << " Applied=" << (applied ? 1 : 0) << " (" << lat_ms << " ms)\n";
    }

    // Write audit log if enabled
    const char *audit_env = "/tmp/laya_director_audit.log";
    std::ofstream af(audit_env, std::ios::app);
    if (af.is_open()) {
      std::string strat = "VF=" + std::to_string(pred_vf) +
                          ", IF=" + std::to_string(pred_if) +
                          ", UF=" + std::to_string(pred_uf) +
                          ", TF=" + (pred_tf ? "True" : "False");
      af << "{"
         << "\"manifest\": \"" << escapeJsonString(F.ManifestText) << "\", "
         << "\"strategy\": \"" << strat << "\", "
         << "\"vector_width\": " << pred_vf << ", "
         << "\"interleave\": " << pred_if << ", "
         << "\"unroll\": " << pred_uf << ", "
         << "\"tail_folded\": " << (pred_tf ? "true" : "false") << ", "
         << "\"tail_folded_applied\": " << (tf_applied ? "true" : "false") << ", "
         << "\"confidence\": " << conf << ", "
         << "\"applied\": " << (applied ? "true" : "false")
         << "}\n";
    }

    return {pred_vf, pred_if, pred_uf, pred_tf, conf, applied, false, tf_applied};
  }
};

class MicroIRLoopDirectorDirectorClient {
  std::string SocketPath;
  static NativeDirectorEngine &getEngine() {
    static NativeDirectorEngine Engine;
    static bool Attempted = false;
    if (!Attempted) {
      Attempted = true;
      const char *env_dir = std::getenv("MICRO_IR_LOOP_DIRECTOR_MODEL_DIR");
      std::string base;
      if (env_dir) {
        base = env_dir;
      } else {
        std::ifstream f_sub("/home/jeevan/micro-ir-llvm-loop-director/micro-ir-loop-director/models/micro-ir-loop-director-specialized/director_factorized.onnx");
        if (f_sub.good()) {
          base = "/home/jeevan/micro-ir-llvm-loop-director/micro-ir-loop-director/models/micro-ir-loop-director-specialized";
        } else {
          base = "/home/jeevan/micro-ir-llvm-loop-director/models/micro-ir-loop-director-specialized";
        }
      }
      std::string onnx_int8 = base + "/director_factorized_int8.onnx";
      std::string onnx_fp32 = base + "/director_factorized.onnx";
      std::string vocab_path = base + "/bpe_vocab.txt";
      std::string merges_path = base + "/bpe_merges.txt";

      const char *env_int8 = std::getenv("MICRO_IR_LOOP_DIRECTOR_ENABLE_INT8");
      bool use_int8 = (env_int8 != nullptr && std::string(env_int8) == "1");
      std::string onnx_path = use_int8 ? onnx_int8 : onnx_fp32;
      Engine.init(onnx_path, vocab_path, merges_path);
    }
    return Engine;
  }

public:
  explicit MicroIRLoopDirectorDirectorClient(std::string Path = "/tmp/laya_director.sock") 
      : SocketPath(std::move(Path)) {}

  OptimizationDirective query(const DirectorFactSheet &F) {
    const char *force_socket = std::getenv("MICRO_IR_LOOP_DIRECTOR_FORCE_SOCKET");
    if (!force_socket || std::atoi(force_socket) == 0) {
      NativeDirectorEngine &Engine = getEngine();
      if (Engine.isReady()) {
        return Engine.predict(F);
      }
    }

    // Socket fallback if ONNX engine cannot be initialized or socket explicitly forced
    int Sock = socket(AF_UNIX, SOCK_STREAM, 0);
    if (Sock < 0) return {1, 1, 1, false, 0.0, false, false, false};

    sockaddr_un Addr{};
    Addr.sun_family = AF_UNIX;
    std::strncpy(Addr.sun_path, SocketPath.c_str(), sizeof(Addr.sun_path) - 1);

    if (connect(Sock, reinterpret_cast<sockaddr*>(&Addr), sizeof(Addr)) < 0) {
      close(Sock);
      return {1, 1, 1, false, 0.0, false, false, false};
    }

    std::ostringstream Payload;
    Payload << "{\"manifest\": \"" << escapeJsonString(F.ManifestText) << "\"}\n";
    std::string Req = Payload.str();
    write(Sock, Req.c_str(), Req.size());

    char Buffer[256];
    ssize_t Bytes = read(Sock, Buffer, sizeof(Buffer) - 1);
    close(Sock);

    if (Bytes <= 0) return {1, 1, 1, false, 0.0, false, false, false};
    Buffer[Bytes] = '\0';

    std::istringstream Res(Buffer);
    std::vector<std::string> tokens;
    std::string tok;
    while (Res >> tok) tokens.push_back(tok);

    unsigned VW = 1, IC = 1, UC = 1;
    bool TF = false;
    double Conf = 0.0;
    bool Applied = false;
    bool TFApplied = false;

    if (tokens.size() >= 7) {
      VW = std::stoul(tokens[0]);
      IC = std::stoul(tokens[1]);
      UC = std::stoul(tokens[2]);
      TF = (std::stoul(tokens[3]) != 0);
      Conf = std::stod(tokens[4]);
      Applied = (std::stoul(tokens[5]) != 0);
      TFApplied = (std::stoul(tokens[6]) != 0);
    }
    return {VW, IC, UC, TF, Conf, Applied, false, TFApplied};
  }
};
