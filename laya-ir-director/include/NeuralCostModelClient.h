#pragma once

#include <string>
#include <vector>
#include <memory>
#include <cmath>
#include <algorithm>
#include <chrono>
#include <iostream>
#include <onnxruntime_cxx_api.h>
#include "MicroIRTokenizer.h"
#include "CanonicalIRExtractor.h"

namespace laya {

struct OptimizationDirective {
  unsigned VectorWidth = 1;      // 1, 2, 4, 8
  unsigned InterleaveCount = 1; // 1, 2, 4
  unsigned UnrollCount = 1;     // 1, 2, 4
  bool AuthorizeReassoc = false;
  float PredictedLogSpeedup = 0.0f;
  bool ShouldApply = false;
  double LatencyMs = 0.0;
};

struct CandidateSchedule {
  unsigned vf;
  unsigned ic;
  unsigned uc;
  int reassoc;
  float feat[4];
};

class NeuralCostModelClient {
  Ort::Env env;
  Ort::SessionOptions session_options;
  std::unique_ptr<Ort::Session> session;
  MicroIRTokenizer tokenizer;
  bool ready = false;
  std::vector<CandidateSchedule> candidates;

  void initCandidates() {
    candidates = {
      // 1. Baseline parity / conservative
      {1, 1, 1, 0, {0.0f, 0.0f, 0.0f, 0.0f}},
      {1, 1, 2, 0, {0.0f, 0.0f, 0.5f, 0.0f}},
      {1, 1, 4, 0, {0.0f, 0.0f, 1.0f, 0.0f}},
      {1, 2, 1, 0, {0.0f, 0.5f, 0.0f, 0.0f}},

      // 2. Vector streaming without reduction reassociation
      {2, 1, 1, 0, {0.3333f, 0.0f, 0.0f, 0.0f}},
      {2, 1, 2, 0, {0.3333f, 0.0f, 0.5f, 0.0f}},
      {4, 1, 1, 0, {0.6667f, 0.0f, 0.0f, 0.0f}},
      {4, 1, 2, 0, {0.6667f, 0.0f, 0.5f, 0.0f}},
      {4, 1, 4, 0, {0.6667f, 0.0f, 1.0f, 0.0f}},
      {4, 2, 1, 0, {0.6667f, 0.5f, 0.0f, 0.0f}},
      {4, 2, 2, 0, {0.6667f, 0.5f, 0.5f, 0.0f}},
      {8, 1, 1, 0, {1.0f, 0.0f, 0.0f, 0.0f}},

      // 3. Vector streaming with reduction reassociation authorized (Compute Contractions)
      {2, 1, 1, 1, {0.3333f, 0.0f, 0.0f, 1.0f}},
      {2, 1, 2, 1, {0.3333f, 0.0f, 0.5f, 1.0f}},
      {2, 1, 4, 1, {0.3333f, 0.0f, 1.0f, 1.0f}},
      {4, 1, 1, 1, {0.6667f, 0.0f, 0.0f, 1.0f}},
      {4, 1, 2, 1, {0.6667f, 0.0f, 0.5f, 1.0f}}, // Peak contraction candidate (VF=4, UF=2, Reassoc=1)
      {4, 1, 4, 1, {0.6667f, 0.0f, 1.0f, 1.0f}}, // Peak contraction candidate (VF=4, UF=4, Reassoc=1)
      {4, 2, 1, 1, {0.6667f, 0.5f, 0.0f, 1.0f}},
      {4, 2, 2, 1, {0.6667f, 0.5f, 0.5f, 1.0f}},
      {4, 2, 4, 1, {0.6667f, 0.5f, 1.0f, 1.0f}},
      {8, 1, 1, 1, {1.0f, 0.0f, 0.0f, 1.0f}},
      {8, 1, 2, 1, {1.0f, 0.0f, 0.5f, 1.0f}},
      {8, 2, 2, 1, {1.0f, 0.5f, 0.5f, 1.0f}}
    };
  }

public:
  NeuralCostModelClient() : env(ORT_LOGGING_LEVEL_WARNING, "MicroIRLoopDirectorMicroIR") {
    session_options.SetIntraOpNumThreads(1);
    session_options.SetInterOpNumThreads(1);
    initCandidates();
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

  OptimizationDirective scoreLoop(const CanonicalLoopIR &loopIR) {
    if (!ready) {
      return {1, 1, 1, false, 0.0f, false, 0.0};
    }

    auto t_start = std::chrono::high_resolution_clock::now();

    // 1. Encode tokens
    const size_t max_len = 128;
    std::vector<int64_t> input_ids, attn_mask;
    tokenizer.encode(loopIR.Tokens, max_len, input_ids, attn_mask);

    // 2. Prepare candidate tensor [1, 12, 4]
    const size_t num_cands = candidates.size();
    std::vector<float> cand_data(num_cands * 4);
    for (size_t i = 0; i < num_cands; ++i) {
      for (size_t f = 0; f < 4; ++f) {
        cand_data[i * 4 + f] = candidates[i].feat[f];
      }
    }

    Ort::MemoryInfo mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    std::vector<int64_t> ids_shape = {1, (int64_t)max_len};
    std::vector<int64_t> cand_shape = {1, (int64_t)num_cands, 4};

    Ort::Value in_ids = Ort::Value::CreateTensor<int64_t>(mem_info, input_ids.data(), input_ids.size(), ids_shape.data(), ids_shape.size());
    Ort::Value in_mask = Ort::Value::CreateTensor<int64_t>(mem_info, attn_mask.data(), attn_mask.size(), ids_shape.data(), ids_shape.size());
    Ort::Value in_cands = Ort::Value::CreateTensor<float>(mem_info, cand_data.data(), cand_data.size(), cand_shape.data(), cand_shape.size());

    const char* input_names[] = {"input_ids", "attn_mask", "candidate_vecs"};
    const char* output_names[] = {"predicted_scores", "reassoc_logits", "spill_logits"};
    std::vector<Ort::Value> inputs;
    inputs.push_back(std::move(in_ids));
    inputs.push_back(std::move(in_mask));
    inputs.push_back(std::move(in_cands));

    auto outputs = session->Run(Ort::RunOptions{nullptr}, input_names, inputs.data(), inputs.size(), output_names, 3);
    float* scores = outputs[0].GetTensorMutableData<float>();

    // 3. Find candidate with maximum predicted log-speedup
    int best_idx = 0;
    float best_score = scores[0];
    for (size_t i = 1; i < num_cands; ++i) {
      if (scores[i] > best_score) {
        best_score = scores[i];
        best_idx = (int)i;
      }
    }

    auto t_end = std::chrono::high_resolution_clock::now();
    double lat_ms = std::chrono::duration<double, std::milli>(t_end - t_start).count();

    const auto &best_sched = candidates[best_idx];
    
    // Safety Threshold: only apply if predicted speedup >= 1.02x (log_speedup >= 0.0198)
    bool should_apply = (best_score >= 0.02f);
    if (loopIR.IsStencil && (best_sched.uc > 1 || best_sched.ic > 1)) {
      // Guardrail: suppress aggressive unroll and interleaving on stencils to prevent stack spills
      should_apply = false;
    }

    return {
      best_sched.vf,
      best_sched.ic,
      best_sched.uc,
      best_sched.reassoc == 1,
      best_score,
      should_apply,
      lat_ms
    };
  }
};

} // namespace laya

