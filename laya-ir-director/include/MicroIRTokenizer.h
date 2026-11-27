#pragma once

#include <string>
#include <vector>
#include <unordered_map>
#include <fstream>
#include <sstream>
#include <iostream>

class MicroIRTokenizer {
  std::unordered_map<std::string, int64_t> vocab;
  int64_t pad_id = 0;
  int64_t unk_id = 1;
  int64_t cls_id = 2;
  int64_t sep_id = 3;
  bool loaded = false;

public:
  MicroIRTokenizer() = default;

  bool load(const std::string &vocab_json_path) {
    std::ifstream f(vocab_json_path);
    if (!f.is_open()) return false;
    
    std::stringstream buffer;
    buffer << f.rdbuf();
    std::string content = buffer.str();

    // Simple JSON key-value parser for {"token": id}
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

    if (vocab.count("<PAD>")) pad_id = vocab["<PAD>"];
    if (vocab.count("<UNK>")) unk_id = vocab["<UNK>"];
    if (vocab.count("<CLS>")) cls_id = vocab["<CLS>"];
    if (vocab.count("<SEP>")) sep_id = vocab["<SEP>"];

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
        out_ids.push_back(unk_id);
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

