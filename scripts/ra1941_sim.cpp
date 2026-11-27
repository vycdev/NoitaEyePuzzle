// Synthetic Noita puzzle decks. Emit at the selected site, then advance and rearrange.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int Cards = 83;
constexpr int Alphabet = 27;
constexpr int MaxLength = 136;
constexpr int CopiesPerKey = 8;
constexpr int SideStride = 8;
constexpr std::array<int, 9> Lengths{98, 102, 117, 101, 136, 123, 118, 119, 113};
using Deck = std::array<int, Cards>;
using Body = std::array<int, MaxLength>;
using Panel = std::array<Body, 9>;

struct Rng {
    uint64_t state;
    uint64_t next() {
        uint64_t z = (state += 0x9e3779b97f4a7c15ULL);
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
        z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
        return z ^ (z >> 31);
    }
    int pick(int bound) {
        assert(bound > 0);
        const uint64_t n = bound;
        const uint64_t threshold = -n % n;
        uint64_t value;
        do {
            value = next();
        } while (value < threshold);
        return static_cast<int>(value % n);
    }
    template<class Container>
    void shuffle(Container& values, int count) {
        for (int i = count - 1; i > 0; --i)
            std::swap(values[i], values[pick(i + 1)]);
    }
};

Deck identity() {
    Deck row;
    std::iota(row.begin(), row.end(), 0);
    return row;
}

Deck select(Rng& rng, int n, int count) {
    Deck values = identity();
    for (int i = 0; i < count; ++i)
        std::swap(values[i], values[i + rng.pick(n - i)]);
    return values;
}

Deck derangement(Rng& rng, const Deck& support, int count) {
    Deck images = support;
    while (true) {
        rng.shuffle(images, count);
        bool valid = true;
        for (int i = 0; i < count; ++i)
            valid &= images[i] != support[i];
        if (valid)
            break;
    }
    Deck row = identity();
    for (int i = 0; i < count; ++i)
        row[support[i]] = images[i];
    return row;
}

Deck wide(Rng& rng, int cap) {
    // C(83,k) !k, for k=0..6, so every legal permutation is equiprobable.
    constexpr std::array<uint64_t, 7> defects{1, 0, 1, 2, 9, 44, 265};
    std::array<uint64_t, 7> exact{};
    uint64_t subset = 1;
    uint64_t total = 0;
    for (int width = 0; width <= cap; ++width) {
        exact[width] = subset * defects[width];
        total += exact[width];
        subset = subset * (Cards - width) / (width + 1);
    }
    uint64_t ticket;
    do {
        ticket = rng.next();
    } while (ticket < -total % total);
    ticket %= total;
    int width = 0;
    while (ticket >= exact[width]) {
        ticket -= exact[width];
        ++width;
    }
    return derangement(rng, select(rng, Cards, width), width);
}

Deck narrow(Rng& rng) {
    constexpr int three = Cards * (Cards - 1) * (Cards - 2) / 3;
    constexpr int doubleSwap = Cards * (Cards - 1) * (Cards - 2) * (Cards - 3) / 8;
    int kind = rng.pick(1 + three + doubleSwap);
    Deck row = identity();
    if (kind == 0)
        return row;
    const auto sites = select(rng, Cards, kind <= three ? 3 : 4);
    if (kind <= three) {
        row[sites[0]] = sites[1];
        row[sites[1]] = sites[2];
        row[sites[2]] = sites[0];
    } else {
        std::swap(row[sites[0]], row[sites[1]]);
        std::swap(row[sites[2]], row[sites[3]]);
    }
    return row;
}

struct Move {
    std::array<int, Cards> from{};
    std::array<int, Cards> to{};
    int count = 0;

    explicit Move(const Deck& row = identity()) {
        for (int i = 0; i < Cards; ++i) {
            if (i != row[i]) {
                from[count] = row[i];
                to[count] = i;
                ++count;
            }
        }
    }
};

struct Key {
    std::array<int, Alphabet> readers{};
    std::array<Move, Alphabet> moves;
    Deck reset = identity();
};

int wrap(int offset) {
    return offset >= Cards ? offset - Cards : offset;
}

Key make_key(char kind, int width, int knob, Rng& rng) {
    Key key;
    auto bars = select(rng, Cards - Alphabet - 1, Alphabet - 1);
    std::sort(bars.begin(), bars.begin() + Alphabet - 1);
    key.readers[0] = rng.pick(Cards);
    int previous = -1;
    for (int i = 1; i < Alphabet; ++i) {
        key.readers[i] = wrap(key.readers[i - 1] + bars[i - 1] - previous + 1);
        previous = bars[i - 1];
    }
    rng.shuffle(key.readers, Alphabet);
    std::array<Deck, 4> palette;
    std::array<int, Alphabet> labels{};
    if (kind == 'B') {
        palette[0] = identity();
        for (int row = 1; row < width; ++row) {
            do {
                palette[row] = wide(rng, 4);
            } while (std::find(palette.begin(), palette.begin() + row, palette[row]) != palette.begin() + row);
        }
        int used;
        const int cutoff = knob == 75 ? 750 : 875;
        do {
            used = 0;
            for (int& label : labels) {
                label = rng.pick(1000) < cutoff ? 0 : 1 + rng.pick(width - 1);
                used |= 1 << label;
            }
        } while (used != (1 << width) - 1);
    }

    for (int a = 0; a < Alphabet; ++a) {
        if (kind == 'L' && a != 0)
            key.moves[a] = Move(narrow(rng));
        else if (kind == 'W' && a != 0)
            key.moves[a] = Move(wide(rng, width));
        else if (kind == 'F')
            key.moves[a] = Move(select(rng, Cards, Cards));
        else if (kind == 'S' && a == Alphabet - 1)
            key.moves[a] = Move(derangement(rng, select(rng, Cards, width), width));
        else if (kind == 'B')
            key.moves[a] = Move(palette[labels[a]]);
        else if (kind == 'C') {
            const Deck offsets = select(rng, width, 3);
            Deck sites = identity();
            sites[0] = key.readers[a];
            for (int j = 0; j < 3; ++j)
                sites[j + 1] = wrap(sites[0] + 1 + offsets[j]);
            key.moves[a] = Move(derangement(rng, sites, 4));
        }
    }
    return key;
}

Body encrypt(const Body& plain, int length, const Key& key) {
    Deck deck = key.reset;
    Deck buffer;
    Body cipher{};
    int phase = 0;
    for (int t = 0; t < length; ++t) {
        const int letter = plain[t];
        cipher[t] = deck[wrap(phase + key.readers[letter])];
        phase = wrap(phase + 1);
        const Move& move = key.moves[letter];
        for (int k = 0; k < move.count; ++k)
            buffer[k] = deck[wrap(phase + move.from[k])];
        for (int k = 0; k < move.count; ++k)
            deck[wrap(phase + move.to[k])] = buffer[k];
    }
    return cipher;
}

Body prose(const std::string& corpus, Rng& rng) {
    const int start = rng.pick(static_cast<int>(corpus.size()) - MaxLength + 1);
    Body result;
    for (int t = 0; t < MaxLength; ++t)
        result[t] = static_cast<unsigned char>(corpus[start + t]);
    return result;
}

int different(int old, Rng& rng) {
    int draw = rng.pick(Alphabet - 1);
    return draw + (draw >= old);
}

int mutation(int old, int q, Rng& rng) {
    return rng.pick(8) < q ? different(old, rng) : old;
}

Body edited(Body base, int fork, int q, Rng& rng) {
    for (int t = fork; t < MaxLength; ++t)
        base[t] = mutation(base[t], q, rng);
    return base;
}

void split(Panel& text, int depth, std::initializer_list<std::initializer_list<int>> children,
           const std::string& corpus, int q, Rng& rng, bool local) {
    Body parent = text[*children.begin()->begin()];
    std::array<bool, Alphabet> used{};
    int child_index = 0;
    for (const auto& group : children) {
        Body row;
        if (local)
            row = child_index == 0 ? parent : edited(parent, depth, q, rng);
        else {
            row = prose(corpus, rng);
            std::copy_n(parent.begin(), depth, row.begin());
        }
        while (used[row[depth]])
            row[depth] = rng.pick(Alphabet);
        used[row[depth]] = true;
        for (int i : group)
            text[i] = row;
        ++child_index;
    }
}

std::array<uint32_t, 4> profile(const std::string& corpus, int q, Rng& rng, const Key& key) {
    Panel text;
    text.fill(prose(corpus, rng));
    split(text, 2, {{0, 1, 2}, {3, 4, 5, 6, 7, 8}}, corpus, q, rng, false);
    split(text, 5, {{3}, {4, 6, 7, 8}, {5}}, corpus, q, rng, false);
    split(text, 9, {{4}, {6, 7, 8}}, corpus, q, rng, false);
    split(text, 20, {{6}, {7}, {8}}, corpus, q, rng, true);
    split(text, 24, {{0}, {1}, {2}}, corpus, q, rng, true);
    Panel cipher;
    for (int i = 0; i < 9; ++i)
        cipher[i] = encrypt(text[i], Lengths[i], key);
    std::array<uint32_t, 4> counts{};
    for (int i = 0; i < 9; ++i) {
        for (int j = i + 1; j < 9; ++j) {
            if (j <= 2 || i >= 6)
                continue;
            const int start = i <= 2 ? 2 : (i == 4 && j >= 6 ? 9 : 5);
            assert(std::equal(text[i].begin(), text[i].begin() + start, text[j].begin()));
            assert(text[i][start] != text[j][start]);
            for (int t = start; t < std::min(Lengths[i], Lengths[j]); ++t)
                counts[std::min(3, t / 20)] += cipher[i][t] == cipher[j][t];
        }
    }
    return counts;
}

uint32_t equalities(const Body& first, const Body& second, int start, int stop) {
    uint32_t result = 0;
    for (int t = start; t < stop; ++t)
        result |= static_cast<uint32_t>(first[t] == second[t]) << (t - start);
    return result;
}

uint32_t primary_pair(const std::string& corpus, int q, Rng& rng, const Key& key, uint32_t pattern) {
    const Body first = prose(corpus, rng);
    Body second = first;
    for (int t = 24; t < 55; ++t) {
        if (!(pattern & (1u << (t - 24))))
            second[t] = different(first[t], rng);
    }
    const Body spare = prose(corpus, rng);
    second[55] = spare[0];
    second[56] = spare[1];
    second[57] = mutation(first[55], q, rng);
    second[58] = mutation(first[56], q, rng);
    std::copy_n(first.begin() + 57, 20, second.begin() + 59);
    const auto x = encrypt(first, 77, key);
    const auto y = encrypt(second, 79, key);
    bool any_fixed = false;
    for (int t = 57; t < 77; ++t)
        any_fixed |= x[t] == y[t + 2];
    return equalities(x, y, 24, 55) | (static_cast<uint32_t>(any_fixed) << 31);
}

uint32_t primary_triple(const std::string& corpus, Rng& rng, const Key& key, uint32_t pattern) {
    const Body east4 = prose(corpus, rng);
    Body east5 = east4;
    Body west4 = east4;
    for (int t = 20; t < 42; ++t) {
        if (!(pattern & (1u << (t - 20))))
            east5[t] = different(east4[t], rng);
    }
    do {
        west4[20] = different(east4[20], rng);
    } while (west4[20] == east5[20]);
    west4[21] = east5[21];
    west4[22] = different(east4[22], rng);
    const auto first = encrypt(east4, 42, key);
    const auto second = encrypt(west4, 24, key);
    const auto third = encrypt(east5, 42, key);
    return equalities(first, third, 20, 42)
        | (equalities(first, second, 20, 24) << 22)
        | (equalities(second, third, 20, 22) << 26);
}

struct Span {
    int start, stop, offset;
};

struct Transition {
    int fork;
    Span left, right;
};

using Map = std::array<int, Cards>;

Map chart(const Body& first, const Body& second, Span span) {
    Map forward, reverse;
    forward.fill(-1);
    reverse.fill(-1);
    for (int t = span.start; t < span.stop; ++t) {
        const int x = first[t], y = second[t + span.offset];
        assert(forward[x] == -1 || forward[x] == y);
        assert(reverse[y] == -1 || reverse[y] == x);
        forward[x] = y;
        reverse[y] = x;
    }
    return forward;
}

std::array<uint32_t, 4> side_counts(const std::string& corpus, int q, Rng& rng, const Key& key,
                                    const std::vector<Transition>& transitions) {
    std::array<uint32_t, 4> result{};
    const Body base = prose(corpus, rng);
    Body one = edited(base, 20, q, rng);
    Body two = edited(base, 20, q, rng);
    one[20] = different(base[20], rng);
    do {
        two[20] = different(base[20], rng);
    } while (one[20] == two[20]);
    std::copy_n(base.begin() + 56, 33, one.begin() + 57);
    std::copy_n(base.begin() + 59, 17, two.begin() + 61);
    const auto first = encrypt(base, 89, key);
    const auto once = chart(first, encrypt(one, 90, key), {56, 89, 1});
    const auto twice = chart(first, encrypt(two, 78, key), {59, 76, 2});
    for (int x = 0; x < Cards; ++x) {
        if (twice[x] >= 0 && once[x] >= 0 && once[once[x]] >= 0) {
            ++result[0];
            result[1] += twice[x] == once[once[x]];
        }
    }
    for (const auto& transition : transitions) {
        const auto left = transition.left;
        const auto right = transition.right;
        const auto original = prose(corpus, rng);
        auto companion = edited(original, transition.fork, q, rng);
        companion[transition.fork] = different(original[transition.fork], rng);
        for (Span s : {left, right})
            std::copy_n(original.begin() + s.start, s.stop - s.start,
                        companion.begin() + s.start + s.offset);
        const auto x = encrypt(original, right.stop, key);
        const auto y = encrypt(companion, right.stop + right.offset, key);
        const auto before = chart(x, y, left);
        const auto after = chart(x, y, right);
        for (int g = 0; g < Cards; ++g) {
            if (before[g] >= 0 && after[g] >= 0) {
                ++result[2];
                result[3] += before[g] == after[g];
            }
        }
    }
    return result;
}

void audit() {
    // Text-format test hook. Reset and complete rows come from the Python model.
    int packets;
    std::cin >> packets;
    while (packets-- > 0) {
        Key key;
        for (int& reader : key.readers)
            std::cin >> reader;
        for (int& glyph : key.reset)
            std::cin >> glyph;
        for (auto& move : key.moves) {
            Deck row;
            for (int& value : row)
                std::cin >> value;
            move = Move(row);
        }
        int length;
        std::cin >> length;
        assert(length <= MaxLength);
        Body text{};
        for (int t = 0; t < length; ++t)
            std::cin >> text[t];
        const Body cipher = encrypt(text, length, key);
        for (int t = 0; t < length; ++t)
            std::cout << cipher[t] << ' ';
        std::cout << '\n';
    }
}

void generate(int argc, char** argv) {
    if (argc != 14)
        throw std::runtime_error("expected cases, seed, kind, width, knob, two masks, four corpora and side geometry");
    const int count = std::stoi(argv[2]);
    const uint64_t seed = std::stoull(argv[3]);
    const char kind = argv[4][0];
    const int width = std::stoi(argv[5]);
    const int knob = std::stoi(argv[6]);
    const auto pattern1 = static_cast<uint32_t>(std::stoul(argv[7]));
    const auto pattern2 = static_cast<uint32_t>(std::stoul(argv[8]));
    std::array<std::string, 4> corpora;
    for (int i = 0; i < 4; ++i) {
        std::ifstream input(argv[9 + i], std::ios::binary);
        corpora[i].assign(std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>());
        assert(corpora[i].size() > MaxLength);
    }
    std::vector<Transition> transitions;
    if (std::string(argv[13]) != "-") {
        std::ifstream input(argv[13]);
        Transition row;
        while (input >> row.fork >> row.left.start >> row.left.stop >> row.left.offset
                     >> row.right.start >> row.right.stop >> row.right.offset)
            transitions.push_back(row);
        assert(transitions.size() == 7);
    }
    for (int i = 0; i < count; ++i) {
        const int stratum = i % 12;
        const auto& corpus = corpora[stratum % 4];
        const int q = 1 << (stratum / 4);
        Rng streams{seed + static_cast<uint64_t>(i) * 0xd2b74407b1ce6e93ULL};
        Rng key_rng{streams.next()}, pair_rng{streams.next()}, triple_rng{streams.next()},
            profile_rng{streams.next()}, side_rng{streams.next()};
        const Key key = make_key(kind, width, knob, key_rng);
        std::array<uint32_t, 2 * CopiesPerKey + 8> result{};
        for (int copy = 0; copy < CopiesPerKey; ++copy) {
            result[copy] = primary_pair(corpus, q, pair_rng, key, pattern1);
            result[CopiesPerKey + copy] = primary_triple(corpus, triple_rng, key, pattern2);
        }
        const auto counts = profile(corpus, q, profile_rng, key);
        std::copy(counts.begin(), counts.end(), result.begin() + 2 * CopiesPerKey);
        if (!transitions.empty() && (i / 12) % SideStride == 0) {
            const auto sides = side_counts(corpus, q, side_rng, key, transitions);
            std::copy(sides.begin(), sides.end(), result.end() - 4);
        }
        std::cout.write(reinterpret_cast<const char*>(result.data()), sizeof(result));
    }
    if (!std::cout)
        throw std::runtime_error("simulation output write failed");
}
} // namespace

int main(int argc, char** argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    if (argc == 2 && std::string(argv[1]) == "audit")
        audit();
    else if (argc > 1 && std::string(argv[1]) == "draw")
        generate(argc, argv);
    else
        throw std::runtime_error("expected audit or draw");
}
