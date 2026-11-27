#pragma once

#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <cstdint>
#include <cctype>

struct MicroIRLoopDirectorBPEPairHash {
  std::size_t operator()(const std::pair<std::string, std::string> &p) const {
    std::size_t h1 = std::hash<std::string>{}(p.first);
    std::size_t h2 = std::hash<std::string>{}(p.second);
    return h1 ^ (h2 << 1);
  }
};

class MicroIRLoopDirectorBPETokenizer {
  std::unordered_map<std::string, int64_t> vocab;
  std::unordered_map<std::pair<std::string, std::string>, int, MicroIRLoopDirectorBPEPairHash> bpe_ranks;
  std::string byte_encoder[256];
  bool loaded = false;

  static std::string codepoint_to_utf8(uint32_t cp) {
    std::string out;
    if (cp <= 0x7F) {
      out.push_back((char)cp);
    } else if (cp <= 0x7FF) {
      out.push_back((char)(0xC0 | ((cp >> 6) & 0x1F)));
      out.push_back((char)(0x80 | (cp & 0x3F)));
    } else if (cp <= 0xFFFF) {
      out.push_back((char)(0xE0 | ((cp >> 12) & 0x0F)));
      out.push_back((char)(0x80 | ((cp >> 6) & 0x3F)));
      out.push_back((char)(0x80 | (cp & 0x3F)));
    }
    return out;
  }

  void init_byte_encoder() {
    std::vector<int> bs;
    for (int b = '!'; b <= '~'; ++b) bs.push_back(b);
    for (int b = 161; b <= 172; ++b) bs.push_back(b);
    for (int b = 174; b <= 255; ++b) bs.push_back(b);
    std::vector<int> cs = bs;
    int n = 0;
    for (int b = 0; b < 256; ++b) {
      bool found = false;
      for (int x : bs) { if (x == b) { found = true; break; } }
      if (!found) {
        bs.push_back(b);
        cs.push_back(256 + n);
        n++;
      }
    }
    for (size_t i = 0; i < bs.size(); ++i) {
      byte_encoder[(unsigned char)bs[i]] = codepoint_to_utf8(cs[i]);
    }
  }

public:
  MicroIRLoopDirectorBPETokenizer() {
    init_byte_encoder();
  }

  bool isLoaded() const { return loaded; }

  bool load(const std::string &vocab_path, const std::string &merges_path) {
    std::ifstream vf(vocab_path);
    if (!vf.is_open()) return false;
    std::string line;
    while (std::getline(vf, line)) {
      if (line.empty()) continue;
      size_t tab = line.find('\t');
      if (tab != std::string::npos) {
        int64_t id = std::stoll(line.substr(0, tab));
        std::string tok = line.substr(tab + 1);
        vocab[tok] = id;
      }
    }

    std::ifstream mf(merges_path);
    if (!mf.is_open()) return false;
    int rank = 0;
    while (std::getline(mf, line)) {
      if (line.empty()) continue;
      size_t tab = line.find('\t');
      if (tab != std::string::npos) {
        std::string first = line.substr(0, tab);
        std::string second = line.substr(tab + 1);
        bpe_ranks[{first, second}] = rank++;
      }
    }
    loaded = true;
    return true;
  }

  std::vector<std::string> split_chunks(const std::string &s) const {
    std::vector<std::string> chunks;
    size_t i = 0, n = s.size();
    while (i < n) {
      size_t start = i;
      if (s[i] == ' ') {
        i++;
        if (i >= n) {
          chunks.push_back(" ");
          break;
        }
      }
      if (i < n && (std::isalpha((unsigned char)s[i]) || s[i] == '_')) {
        while (i < n && (std::isalnum((unsigned char)s[i]) || s[i] == '_')) i++;
        chunks.push_back(s.substr(start, i - start));
      } else if (i < n && std::isdigit((unsigned char)s[i])) {
        while (i < n && std::isdigit((unsigned char)s[i])) i++;
        chunks.push_back(s.substr(start, i - start));
      } else if (i < n && !std::isspace((unsigned char)s[i])) {
        while (i < n && !std::isspace((unsigned char)s[i]) && !std::isalnum((unsigned char)s[i]) && s[i] != '_') i++;
        chunks.push_back(s.substr(start, i - start));
      } else {
        while (i < n && std::isspace((unsigned char)s[i])) i++;
        chunks.push_back(s.substr(start, i - start));
      }
    }
    return chunks;
  }

  std::vector<std::string> bpe(const std::string &token) const {
    std::vector<std::string> word;
    size_t i = 0;
    while (i < token.size()) {
      unsigned char c = token[i];
      size_t len = 1;
      if ((c & 0xE0) == 0xC0) len = 2;
      else if ((c & 0xF0) == 0xE0) len = 3;
      else if ((c & 0xF8) == 0xF0) len = 4;
      if (i + len > token.size()) len = token.size() - i;
      word.push_back(token.substr(i, len));
      i += len;
    }

    if (word.size() <= 1) return word;

    while (true) {
      int min_rank = 1000000;
      std::pair<std::string, std::string> best_pair;
      bool found = false;

      for (size_t j = 0; j + 1 < word.size(); ++j) {
        auto it = bpe_ranks.find({word[j], word[j+1]});
        if (it != bpe_ranks.end()) {
          if (it->second < min_rank) {
            min_rank = it->second;
            best_pair = it->first;
            found = true;
          }
        }
      }

      if (!found) break;

      std::vector<std::string> new_word;
      size_t j = 0;
      while (j < word.size()) {
        if (j + 1 < word.size() && word[j] == best_pair.first && word[j+1] == best_pair.second) {
          new_word.push_back(word[j] + word[j+1]);
          j += 2;
        } else {
          new_word.push_back(word[j]);
          j += 1;
        }
      }
      word = std::move(new_word);
      if (word.size() <= 1) break;
    }
    return word;
  }

  std::vector<int64_t> encode(const std::string &text, size_t max_len = 192) const {
    std::vector<int64_t> ids;
    ids.push_back(50281); // [CLS]

    std::vector<std::string> chunks = split_chunks(text);
    for (const auto &chunk : chunks) {
      std::string encoded_bytes;
      for (unsigned char b : chunk) {
        encoded_bytes += byte_encoder[b];
      }
      for (const auto &bpe_tok : bpe(encoded_bytes)) {
        auto it = vocab.find(bpe_tok);
        if (it != vocab.end()) {
          ids.push_back(it->second);
        }
      }
    }
    ids.push_back(50282); // [SEP]

    if (ids.size() > max_len) {
      ids.resize(max_len);
      ids.back() = 50282;
    }
    return ids;
  }
};
