#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstddef>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <queue>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace {
constexpr int n = 83;
constexpr int shards = 128;
constexpr uint64_t word_stride = 16;
constexpr uint64_t group_stride = 100'000'000;
using Deck = std::array<uint8_t, n>;

const Deck identity = [] {
    Deck deck{};
    std::iota(deck.begin(), deck.end(), 0);
    return deck;
}();

Deck rank_of(const Deck& deck) {
    Deck rank;
    for (int i = 0; i < n; ++i) rank[deck[i]] = i;
    return rank;
}

std::vector<uint16_t> characters(std::string_view word) {
    std::vector<uint16_t> chars;
    for (size_t i = 0; i < word.size(); ++i) {
        const auto a = uint8_t(word[i]);
        if (a < 128) {
            chars.push_back(a);
        } else {
            assert(i + 1 < word.size() && (a & 0xE0) == 0xC0);
            const auto b = uint8_t(word[++i]);
            chars.push_back(((a & 31) << 6) | (b & 63));
        }
    }
    return chars;
}

Deck numeric(const std::vector<uint16_t>& first, const std::vector<uint16_t>& second = {}) {
    Deck deck;
    bool present[n] = {};
    int next = 0;
    for (const auto* word : {&first, &second}) {
        for (auto ch : *word) {
            const auto v = ch % n;
            if (!present[v]) {
                deck[next++] = v;
                present[v] = true;
            }
        }
    }
    for (int i = 0; i < n; ++i) if (!present[i]) deck[next++] = i;
    return deck;
}

Deck columnar(const std::vector<uint16_t>& word) {
    // First arrange indices of one period by stable character order. A full
    // output group then consists of the corresponding columns interleaved
    // chronologically, preserving the original numeric position tiebreak.
    Deck deck = identity;
    uint16_t letters[n];
    for (int i = 0; i < n; ++i) letters[i] = word[i % word.size()];
    std::sort(deck.begin(), deck.end(), [&](int a, int b) {
        return letters[a] < letters[b] || (letters[a] == letters[b] && a < b);
    });
    return deck;
}

Deck rc4(std::string_view word) {
    Deck deck = identity;
    unsigned j = 0, k = 0;
    for (int i = 0; i < n; ++i) {
        j = (j + deck[i] + uint8_t(word[k])) % n;
        std::swap(deck[i], deck[j]);
        if (++k == word.size()) k = 0;
    }
    return deck;
}

void count_cut(Deck& deck, int count) {
    std::rotate(deck.begin(), deck.begin() + count, deck.end() - 1);
}

Deck solitaire(std::string_view word) {
    Deck deck = identity;
    for (auto ch : word) {
        for (auto joker : {81, 82, 82}) {
            auto pos = std::find(deck.begin(), deck.end(), joker);
            if (pos == deck.end() - 1) {
                std::memmove(deck.data()+2, deck.data()+1, n-2);
                deck[1] = joker;
            } else {
                std::swap(*pos, *(pos+1));
            }
        }
        auto a = std::find(deck.begin(), deck.end(), 81);
        auto b = std::find(deck.begin(), deck.end(), 82);
        if (b < a) std::swap(a, b);
        Deck next;
        auto out = std::copy(b+1, deck.end(), next.begin());
        out = std::copy(a, b+1, out);
        std::copy(deck.begin(), a, out);
        deck = next;
        count_cut(deck, std::min(82, int(deck.back())+1));
        count_cut(deck, ch-'A'+1);
    }
    return deck;
}

std::array<uint32_t, 256> crc_table(bool normal) {
    std::array<uint32_t, 256> table{};
    for (uint32_t i = 0; i < 256; ++i) {
        uint32_t c = normal ? i << 24 : i;
        for (int k = 0; k < 8; ++k) {
            c = normal ? (c << 1) ^ (c >> 31 ? 0x04C11DB7u : 0)
                       : (c >> 1) ^ (c & 1 ? 0xEDB88320u : 0);
        }
        table[i] = c;
    }
    return table;
}

uint32_t crc(std::string_view word, bool normal) {
    static const auto high = crc_table(true), low = crc_table(false);
    uint32_t c = 0xFFFFFFFF;
    for (auto ch : word) {
        c = normal ? (c << 8) ^ high[(c >> 24) ^ uint8_t(ch)]
                   : (c >> 8) ^ low[(c & 255) ^ uint8_t(ch)];
    }
    return c ^ 0xFFFFFFFF;
}

Deck park_miller(uint32_t crc_value, bool removal) {
    constexpr uint64_t p = 2147483647, a = 16807;
    uint64_t state = 1 + crc_value % (p-1);
    Deck work = identity, result;
    for (int i = n-1; i > 0; --i) {
        state = (a * state) % p;
        const int j = -int(double(i+1) * (double(state) * -4.656612875e-10));
        if (removal) {
            result[n-i-1] = work[j];
            std::memmove(work.data()+j, work.data()+j+1, i-j);
        } else {
            std::swap(work[i], work[j]);
        }
    }
    if (!removal) return work;
    result[n-1] = work[0];  // Last source draw advances state but has only one possible index.
    return result;
}

template<class Sink>
void word_decks(std::string_view word, std::string_view lower, Sink emit) {
    const auto chars = characters(word);
    emit(0, numeric(chars));
    emit(1, columnar(chars));
    std::vector<uint16_t> mixed;
    for (auto c : chars) {
        if (c >= 'A' && c <= 'Z' && std::find(mixed.begin(), mixed.end(), c) == mixed.end()) {
            mixed.push_back(c);
        }
    }
    for (auto c = 'A'; c <= 'Z'; ++c) {
        if (std::find(mixed.begin(), mixed.end(), c) == mixed.end()) mixed.push_back(c);
    }
    emit(2, numeric(mixed));
    emit(3, columnar(mixed));
    emit(4, rc4(word));
    if (std::all_of(chars.begin(), chars.end(), [](auto c) { return c >= 'A' && c <= 'Z'; })) {
        emit(5, solitaire(word));
    }
    for (int variant = 0; variant < 4; ++variant) {
        auto c = crc(variant % 2 ? word : lower, variant >= 2);
        emit(6+variant, park_miller(c, false));
        emit(10+variant, park_miller(c, true));
    }
}

uint64_t hash_rank(const Deck& rank) {
    uint64_t value = 0xC51AEA0F31052B11ull;
    for (size_t i = 0; i + 8 <= rank.size(); i += 8) {
        uint64_t chunk;
        std::memcpy(&chunk, rank.data()+i, sizeof chunk);
        value = (value ^ chunk) * 0x9E3779B97F4A7C15ull;
        value ^= value >> 33;
    }
    value ^= uint64_t(rank[80]) | uint64_t(rank[81]) << 8 | uint64_t(rank[82]) << 16;
    value *= 0xC2B2AE3D27D4EB4Full;
    return value ^ (value >> 32);
}

struct Record {
    uint64_t hash, order;
    Deck rank;
};
constexpr size_t record_size = offsetof(Record, rank) + n;

struct ByOrder {
    bool operator()(const Record& a, const Record& b) const { return a.order < b.order; }
};

class Pool {
public:
    explicit Pool(const std::string& folder) : path(folder) {
        for (int i = 0; i < shards; ++i) {
            files[i] = std::fopen(shard(i).c_str(), "wb");
            if (!files[i]) throw std::runtime_error("Cannot create pool shard");
            std::setvbuf(files[i], nullptr, _IOFBF, 128*1024);
        }
    }

    void add(uint64_t order, const Deck& rank) {
        const Record record{hash_rank(rank), order, rank};
        const int bucket = record.hash % shards;
        if (std::fwrite(&record, record_size, 1, files[bucket]) != 1) {
            throw std::runtime_error("Short pool shard write");
        }
        ++lengths[bucket];
        if (order >= group_stride) ++before[order/group_stride];
    }

    void finish(size_t cap) {
        for (auto handle : files) {
            if (std::fclose(handle)) throw std::runtime_error("Could not close pool shard");
        }
        std::priority_queue<Record, std::vector<Record>, ByOrder> selected;
        for (int i = 0; i < shards; ++i) {
            std::vector<Record> rows(lengths[i]);
            std::ifstream input(shard(i), std::ios::binary);
            for (auto& row : rows) input.read(reinterpret_cast<char*>(&row), record_size);
            if (!input) throw std::runtime_error("Short pool shard read");
            input.close();
            if (std::remove(shard(i).c_str())) throw std::runtime_error("Could not remove pool shard");
            std::sort(rows.begin(), rows.end(), [](const Record& a, const Record& b) {
                if (a.hash != b.hash) return a.hash < b.hash;
                if (a.rank != b.rank) return a.rank < b.rank;
                return a.order < b.order;
            });
            bool archived = false, represented = false;
            Record last{};
            for (const auto& row : rows) {
                if (row.hash != last.hash || row.rank != last.rank) {
                    archived = represented = false;
                    last = row;
                }
                if (row.order < group_stride) {
                    if (archived) throw std::runtime_error("Duplicate archived-menu rank");
                    archived = true;
                    continue;
                }
                if (represented) continue;
                represented = true;
                const auto group = row.order/group_stride;
                ++unique[group];
                if (archived) {
                    ++overlap[group];
                } else if (selected.size() < cap || row.order < selected.top().order) {
                    if (selected.size() == cap) selected.pop();
                    selected.push(row);
                }
            }
        }
        std::vector<Record> ordered;
        while (!selected.empty()) {
            ordered.push_back(selected.top());
            selected.pop();
        }
        std::ofstream output(path+"/selected.bin", std::ios::binary);
        for (auto it = ordered.rbegin(); it != ordered.rend(); ++it) {
            output.write(reinterpret_cast<const char*>(&it->order), sizeof it->order);
            output.write(reinterpret_cast<const char*>(it->rank.data()), n);
        }
        output.close();
        if (!output) throw std::runtime_error("Short selected-menu write");
        std::cout << "group,before,unique,overlap\n";
        for (int group = 1; group <= 7; ++group) {
            std::cout << group << ',' << before[group] << ',' << unique[group] << ','
                      << overlap[group] << '\n';
        }
    }

private:
    std::string shard(int i) const { return path+"/bucket-"+std::to_string(i); }
    std::string path;
    std::array<FILE*, shards> files{};
    std::array<size_t, shards> lengths{};
    std::array<uint64_t, 8> before{}, unique{}, overlap{};
};

using Pair = std::pair<std::string, std::string>;
std::vector<Pair> read_words(const std::string& path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("Cannot read word list "+path);
    std::vector<Pair> words;
    for (std::string line; std::getline(input, line);) {
        const auto split = line.find('\t');
        assert(split != std::string::npos && split > 0 && split+1 < line.size());
        words.emplace_back(line.substr(0, split), line.substr(split+1));
    }
    return words;
}
}

int main(int argc, char** argv) {
    if (argc == 3 && std::string_view(argv[1]) == "parity") {
        auto& output = std::cout;
        for (const auto& [word, lower] : read_words(argv[2])) {
            word_decks(word, lower, [&](int mode, const Deck& deck) {
                const auto rank = rank_of(deck);
                output.put(mode);
                output.write(reinterpret_cast<const char*>(rank.data()), n);
            });
            output.put(static_cast<char>(255));
        }
        return 0;
    }
    assert(argc == 3);
    const std::string folder(argv[1]);
    Pool pool(folder);
    std::ifstream fixed(folder+"/fixed.bin", std::ios::binary);
    assert(fixed);
    for (uint64_t id; fixed.read(reinterpret_cast<char*>(&id), sizeof id);) {
        Deck rank;
        if (!fixed.read(reinterpret_cast<char*>(rank.data()), n)) {
            throw std::runtime_error("Incomplete fixed-rank record");
        }
        pool.add(id, rank);
    }
    for (const int group : {4, 5, 7}) {
        const auto words = read_words(folder+"/words-"+std::to_string(group)+".tsv");
        for (size_t i = 0; i < words.size(); ++i) {
            const auto& [word, lower] = words[i];
            word_decks(word, lower, [&](int mode, const Deck& deck) {
                pool.add(group*group_stride + i*word_stride + mode, rank_of(deck));
            });
        }
        std::cerr << "dictionary group " << group << " generated: " << words.size() << " words\n";
    }
    std::array<std::vector<std::vector<uint16_t>>, 2> frequent;
    for (int lang = 0; lang < 2; ++lang) {
        auto words = read_words(folder+"/pair-"+std::to_string(lang)+".tsv");
        assert(words.size() == 5000);
        for (const auto& [word, lower] : words) frequent[lang].push_back(characters(word));
    }
    uint64_t pair_index = 0;
    // Rank-sum order, with deterministic ties by first rank and then language.
    for (int sum = 0; sum <= 9998; ++sum) {
        for (int a = std::max(0, sum-4999); a <= std::min(4999, sum); ++a) {
            for (auto& words : frequent) {
                pool.add(6*group_stride + pair_index++, rank_of(numeric(words[a], words[sum-a])));
            }
        }
    }
    assert(pair_index == 50'000'000);
    std::cerr << "ordered pairs generated: " << pair_index << '\n';
    pool.finish(std::stoull(argv[2]));
}
