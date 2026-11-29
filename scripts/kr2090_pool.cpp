#include <algorithm>
#include <array>
#include <cassert>
#include <CommonCrypto/CommonDigest.h>
#include <iomanip>
#include <unordered_set>
#include <utility>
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
// The declaration order gives the representative of every exact deck.
// Fingerprints only locate possible duplicates. Equality always compares all 83 ranks.
constexpr uint32_t empty = UINT32_MAX;
struct Word {
    std::string upper, lower;
    std::vector<uint16_t> chars;
};

Deck single_word(const Word& word, int mode) {
    if (mode == 0) return numeric(word.chars);
    if (mode == 1) return columnar(word.chars);
    if (mode == 2 || mode == 3) {
        std::vector<uint16_t> mixed;
        for (auto c : word.chars) {
            if (c >= 'A' && c <= 'Z' && std::find(mixed.begin(), mixed.end(), c) == mixed.end())
                mixed.push_back(c);
        }
        for (auto c = 'A'; c <= 'Z'; ++c) {
            if (std::find(mixed.begin(), mixed.end(), c) == mixed.end()) mixed.push_back(c);
        }
        return mode == 2 ? numeric(mixed) : columnar(mixed);
    }
    if (mode == 4) return rc4(word.upper);
    if (mode == 5) return solitaire(word.upper);
    const int variant = (mode-6)%4;
    return park_miller(crc(variant%2 ? word.upper : word.lower, variant >= 2), mode >= 10);
}

class Recipes {
public:
    explicit Recipes(const std::string& folder) {
        std::ifstream input(folder+"/fixed.bin", std::ios::binary);
        if (!input) throw std::runtime_error("Missing fixed recipes");
        for (uint64_t id; input.read(reinterpret_cast<char*>(&id), sizeof id);) {
            Deck rank;
            if (!input.read(reinterpret_cast<char*>(rank.data()), n))
                throw std::runtime_error("Incomplete fixed rank recipe");
            const unsigned group = id/group_stride, pos = id%group_stride;
            fixed[group].resize(std::max(fixed[group].size(), size_t(pos+1)));
            fixed[group][pos] = rank;
        }
        for (int group : {4, 5, 7}) {
            for (auto& [upper, lower] : read_words(folder+"/words-"+std::to_string(group)+".tsv")) {
                auto chars = characters(upper);
                words[group].push_back({std::move(upper), std::move(lower), std::move(chars)});
            }
        }
        for (int lang = 0; lang < 2; ++lang) {
            for (auto& [upper, lower] : read_words(folder+"/pair-"+std::to_string(lang)+".tsv"))
                pairs[lang].push_back(characters(upper));
            assert(pairs[lang].size() == 5000);
        }
        // Small indices use the same rank-sum ordering as the historical builder.
        for (int sum = 0; sum < 10000; ++sum)
            preceding[sum+1] = preceding[sum] + std::min(sum+1, 9999-sum);
    }

    Deck rank(uint32_t id) const {
        const int group = id/group_stride;
        const uint32_t index = id%group_stride;
        if (group < 4) return fixed[group][index];
        if (group != 6) return rank_of(single_word(words[group][index/word_stride], index%word_stride));

        const auto ordinal = index/2;
        const int sum = std::upper_bound(preceding.begin(), preceding.end(), ordinal)-preceding.begin()-1;
        const int a = std::max(0, sum-4999) + ordinal-preceding[sum];
        const auto& list = pairs[index%2];
        return rank_of(numeric(list[a], list[sum-a]));
    }

    template<class Sink> void emit(int group, Sink sink) const {
        if (group < 4) {
            for (size_t i = 0; i < fixed[group].size(); ++i) {
                // Empty entries are unsupported declarations in the fixed recipes.
                if (fixed[group][i][0] == fixed[group][i][1]) continue;
                sink(group*group_stride+i, fixed[group][i]);
            }
        } else if (group == 6) {
            uint32_t id = group*group_stride;
            for (int sum = 0; sum <= 9998; ++sum) {
                for (int a = std::max(0, sum-4999); a <= std::min(4999, sum); ++a) {
                    for (const auto& list : pairs)
                        sink(id++, rank_of(numeric(list[a], list[sum-a])));
                }
            }
            assert(id == group*group_stride+50'000'000);
        } else {
            for (size_t i = 0; i < words[group].size(); ++i) {
                const auto& word = words[group][i];
                word_decks(word.upper, word.lower, [&](int mode, const Deck& deck) {
                    sink(group*group_stride+i*word_stride+mode, rank_of(deck));
                });
            }
        }
    }

private:
    std::array<std::vector<Deck>, 4> fixed;
    std::array<std::vector<Word>, 8> words;
    std::array<std::vector<std::vector<uint16_t>>, 2> pairs;
    std::array<uint32_t, 10001> preceding{};
};

class Dedup {
public:
    explicit Dedup(const Recipes& recipes) : recipes(recipes), ids(slots, empty), prints(slots) {}

    uint32_t prior_or_insert(uint32_t id, const Deck& rank) {
        const auto hash = hash_rank(rank);
        const auto fingerprint = uint32_t(hash >> 32);
        auto at = hash & (slots-1);
        while (ids[at] != empty) {
            if (prints[at] == fingerprint && recipes.rank(ids[at]) == rank) return ids[at];
            at = (at+1) & (slots-1);
        }
        ids[at] = id;
        prints[at] = fingerprint;
        return empty;
    }

private:
    static constexpr size_t slots = 1u << 26;
    const Recipes& recipes;
    std::vector<uint32_t> ids, prints;
};

void print_digest(CC_SHA256_CTX& hash) {
    unsigned char digest[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256_Final(digest, &hash);
    for (auto byte : digest) std::cout << std::hex << std::setfill('0') << std::setw(2) << int(byte);
    std::cout << std::dec << std::setfill(' ');
}

struct Tally {
    uint64_t declarations = 0, exact = 0, archived = 0, screened = 0, rest = 0;
};

// A consumer may cache compact declaration IDs in memory. No rank shard is written.
template<class Sink> void stream_pool(const Recipes& recipes, Sink sink, std::ostream& replay) {
    constexpr int replay_cap = 19723;
    Dedup seen(recipes);
    std::unordered_set<uint32_t> archive_hits;
    recipes.emit(0, [&](auto id, const auto& rank) { assert(seen.prior_or_insert(id, rank) == empty); });
    int replay_count = 0;
    std::cout << "group,declarations,exact,archived,screened,rest,exact_sha256,rest_sha256\n";
    for (int group = 1; group <= 7; ++group) {
        Tally tally;
        CC_SHA256_CTX exact_hash, rest_hash;
        CC_SHA256_Init(&exact_hash);
        CC_SHA256_Init(&rest_hash);
        recipes.emit(group, [&](uint32_t id, const Deck& rank) {
            ++tally.declarations;
            const auto prior = seen.prior_or_insert(id, rank);
            if (prior != empty && (prior >= group_stride || !archive_hits.insert(prior).second))
                return;
            ++tally.exact;
            CC_SHA256_Update(&exact_hash, rank.data(), rank.size());
            if (prior != empty) {
                ++tally.archived;
            } else if (replay_count < replay_cap) {
                ++tally.screened;
                ++replay_count;
                const uint64_t historical_id = id;
                replay.write(reinterpret_cast<const char*>(&historical_id), sizeof historical_id);
                replay.write(reinterpret_cast<const char*>(rank.data()), n);
            } else {
                ++tally.rest;
                CC_SHA256_Update(&rest_hash, rank.data(), rank.size());
                sink(id, rank);
            }
        });
        std::cout << group << ',' << tally.declarations << ',' << tally.exact << ','
                  << tally.archived << ',' << tally.screened << ',' << tally.rest << ',';
        print_digest(exact_hash);
        std::cout << ',';
        print_digest(rest_hash);
        std::cout << std::endl;
    }
    assert(replay_count == replay_cap);
}
}
#ifndef KR2090_LIBRARY
int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const Recipes recipes(argv[1]);
    std::ofstream replay(argv[2], std::ios::binary);
    stream_pool(recipes, [](uint32_t, const Deck&) {}, replay);
    if (!replay) throw std::runtime_error("Short replay write");
}
#endif
