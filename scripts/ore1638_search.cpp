// Exhaust the identity and single-row width-four changes for a practice packet.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <istream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <time.h>
#include <unordered_set>
#include <vector>

namespace {
constexpr int limit = 29;
using Cards = std::array<int, limit>;

double awake() {
    timespec stamp{};
    clock_gettime(CLOCK_UPTIME_RAW, &stamp);
    return stamp.tv_sec + stamp.tv_nsec / 1e9;
}

struct Row {
    int size = 0;
    std::array<int, 4> sites{};
    std::array<int, 4> sources{};
};

struct Deck {
    Cards at{}, position{};
    int base = 0;

    void advance(const Row& row, int n) {
        if (++base == n) base = 0;
        std::array<int, 4> glyphs{};
        for (int i = 0; i < row.size; ++i) glyphs[i] = at[index(row.sources[i], n)];
        for (int i = 0; i < row.size; ++i) {
            int slot = index(row.sites[i], n);
            at[slot] = glyphs[i];
            position[glyphs[i]] = slot;
        }
    }

    int index(int site, int n) const {
        int slot = site + base;
        return slot >= n ? slot - n : slot;
    }

    int site_of(int glyph, int n) const {
        int site = position[glyph] - base;
        return site < 0 ? site + n : site;
    }
};

struct Body {
    std::vector<int> cipher, fixed;
};

struct Path {
    Deck deck;
    int start;
    bool usable;
};

struct Sweep {
    int n, a, weak;
    Deck reset;
    Cards readers{}, read_at{};
    std::vector<Body> bodies;
    std::vector<Row> rows, catalogue;
    std::vector<int> order;
    std::vector<std::uint64_t> tried, legal;
    std::unordered_set<std::string> texts;
    std::ofstream hits;
    double deadline;
    bool all_keys, seed_legal = false;

    Sweep(std::istream& input, const char* output, double stop, bool toy)
        : hits(output), deadline(stop), all_keys(toy) {
        int count = 0;
        input >> n >> a >> count >> weak;
        if (!input || n < 1 || n > limit || a < 1 || a > n || weak < 0 || weak >= count || !hits)
            throw std::runtime_error("invalid practice header");
        for (int i = 0; i < n; ++i) {
            input >> reset.at[i];
            reset.position[reset.at[i]] = i;
        }
        read_at.fill(-1);
        for (int x = 0; x < a; ++x) {
            input >> readers[x];
            read_at[readers[x]] = x;
        }
        rows.resize(a);
        for (Row& row : rows) {
            for (int i = 0; i < n; ++i) {
                int at = 0;
                input >> at;
                if (at != i) {
                    row.sites[row.size] = i;
                    row.sources[row.size++] = at;
                }
            }
        }
        bodies.resize(count);
        for (Body& body : bodies) {
            int length = 0;
            input >> length;
            body.cipher.resize(length);
            body.fixed.resize(length);
            for (int& x : body.cipher) input >> x;
            for (int& x : body.fixed) input >> x;
        }
        if (!input) throw std::runtime_error("incomplete practice input");
        for (int body = 0; body < count; ++body) if (body != weak) order.push_back(body);
        order.push_back(weak);
        tried.resize(a);
        legal.resize(a);
    }

    void supports(Row& row, int depth, int first) {
        if (depth == row.size) {
            row.sources = row.sites;
            do {
                bool derangement = true;
                for (int i = 0; i < row.size; ++i)
                    if (row.sites[i] == row.sources[i]) derangement = false;
                if (derangement) catalogue.push_back(row);
            } while (std::next_permutation(row.sources.begin(), row.sources.begin() + row.size));
            return;
        }
        for (int i = first; i <= n - (row.size - depth); ++i) {
            row.sites[depth] = i;
            supports(row, depth + 1, i + 1);
        }
    }

    // Up to the first application of the varied row, its replacement cannot
    // change any emission or required letter. Fully fixed bodies can skip
    // that shared prefix. The weak body still decodes from reset.
    Path fixed_prefix(const Body& body, int varied) const {
        Deck deck = reset;
        for (int i = 0; i < static_cast<int>(body.cipher.size()); ++i) {
            int x = body.fixed[i];
            if (x < 0) return {reset, 0, true};
            if (deck.at[deck.index(readers[x], n)] != body.cipher[i]) return {deck, i, false};
            if (x == varied && i + 1 < static_cast<int>(body.cipher.size())) {
                return {deck, i, true};
            }
            deck.advance(rows[x], n);
        }
        return {deck, static_cast<int>(body.cipher.size()), true};
    }

    bool decode(int varied, const Row& replacement, const std::vector<Path>& paths,
                std::string& suffix) const {
        for (int b : order) {
            const Body& body = bodies[b];
            const Path& path = paths[b];
            if (!path.usable) return false;
            Deck deck = path.deck;
            for (int i = path.start; i < static_cast<int>(body.cipher.size()); ++i) {
                int x = body.fixed[i];
                if (x < 0) {
                    x = read_at[deck.site_of(body.cipher[i], n)];
                    if (x < 0) return false;
                } else if (deck.at[deck.index(readers[x], n)] != body.cipher[i]) {
                    return false;
                }
                if (b == weak) suffix.push_back(static_cast<char>(x));
                deck.advance(x == varied ? replacement : rows[x], n);
            }
        }
        return true;
    }

    void record(int varied, const Row& row, const std::string& text) {
        bool fresh = texts.insert(text).second;
        if (!fresh && !all_keys) return;
        hits << varied << ' ' << row.size;
        for (int i = 0; i < row.size; ++i) hits << ' ' << row.sites[i] << ' ' << row.sources[i];
        for (unsigned char c : text) hits << ' ' << static_cast<int>(c);
        hits << '\n';
    }

    bool run() {
        catalogue.push_back(Row{});
        for (int size = 2; size <= std::min(4, n); ++size) {
            Row row;
            row.size = size;
            supports(row, 0, 0);
        }
        std::vector<Path> paths(bodies.size(), Path{reset, 0, true});
        std::string weak_text;
        weak_text.reserve(bodies[weak].cipher.size());
        seed_legal = decode(-1, Row{}, paths, weak_text);
        if (seed_legal) record(-1, Row{}, weak_text);
        for (int varied = 0; varied < a; ++varied) {
            for (int b : order) {
                paths[b] = b == weak ? Path{reset, 0, true} : fixed_prefix(bodies[b], varied);
            }
            for (const Row& row : catalogue) {
                if ((tried[varied] & 255) == 0 && awake() >= deadline) return false;
                // The catalogue stores only active entries. Unused array
                // positions depend on construction order and have no meaning.
                const Row& seed = rows[varied];
                if (row.size == seed.size &&
                    std::equal(row.sites.begin(), row.sites.begin() + row.size, seed.sites.begin()) &&
                    std::equal(row.sources.begin(), row.sources.begin() + row.size, seed.sources.begin())) {
                    continue;
                }
                ++tried[varied];
                weak_text.clear();
                if (decode(varied, row, paths, weak_text)) {
                    ++legal[varied];
                    record(varied, row, weak_text);
                }
            }
        }
        return awake() <= deadline;
    }
};
} // namespace

extern "C" int ore1638_sweep(const char* source, const char* output, const char* counts,
                             double deadline, bool all_keys) {
    try {
        std::istringstream input(source);
        Sweep sweep(input, output, deadline, all_keys);
        bool complete = sweep.run();
        sweep.hits.close();
        std::ofstream summary(counts);
        summary << complete << ' ' << sweep.catalogue.size() << ' ' << sweep.seed_legal << ' '
                << sweep.texts.size() << '\n';
        for (int x = 0; x < sweep.a; ++x) summary << sweep.tried[x] << ' ' << sweep.legal[x] << '\n';
        return sweep.hits && summary ? 0 : 1;
    } catch (...) {
        return 1;
    }
}
