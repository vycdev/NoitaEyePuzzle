// Enumerate one free W4 row using prefix anchors and forced suffix emissions.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>

namespace {
constexpr int cards = 83;
constexpr int messages = 9;
using Small = std::array<int8_t, cards>;

struct Move {
    int count = 0;
    std::array<int, 4> dest{}, src{};

    Move() = default;
    Move(const int *row, int n) {
        for (int i = 0; i < n; ++i) {
            if (row[i] != i) {
                dest[count] = i;
                src[count++] = row[i];
            }
        }
    }
};

struct Deck {
    Small at{}, where{};
    int shift = 0;

    explicit Deck(int n) {
        for (int i = 0; i < n; ++i)
            at[i] = where[i] = i;
    }

    static int wrap(int i, int n) { return (i >= n) ? i - n : i; }

    int slot(int site, int n) const { return at[wrap(site + shift, n)]; }
    int site(int slot, int n) const { return wrap(where[slot] + n - shift, n); }

    void step(const Move &move, int n) {
        shift = wrap(shift + 1, n);
        int moved[4];
        for (int j = 0; j < move.count; ++j)
            moved[j] = slot(move.src[j], n);
        for (int j = 0; j < move.count; ++j) {
            int dest = wrap(move.dest[j] + shift, n);
            where[moved[j]] = dest;
            at[dest] = moved[j];
        }
    }
};

struct Names {
    Small glyph{}, slot{};

    Names() {
        glyph.fill(-1);
        slot.fill(-1);
    }
    bool observe(int from, int emitted) {
        if ((glyph[from] >= 0 && glyph[from] != emitted) ||
            (slot[emitted] >= 0 && slot[emitted] != from))
            return false;
        glyph[from] = emitted;
        slot[emitted] = from;
        return true;
    }
};

struct Scan {
    int n, a, target, bodies;
    const int *begin, *cut, *sites, *text, *cipher;
    std::array<Move, cards> moves;
    Small readers;
    std::array<Deck, messages> states;
    std::array<int, messages> first{};
    Names base;
    bool consistent = true, capped = false;
    uint64_t calls = 0;
    std::chrono::steady_clock::time_point deadline;

    Scan(int n_, int a_, int target_, int bodies_, const int *begin_, const int *cut_,
         const int *sites_, const int *text_, const int *cipher_, const int *held,
         double seconds)
        : n(n_), a(a_), target(target_), bodies(bodies_), begin(begin_), cut(cut_),
          sites(sites_), text(text_), cipher(cipher_),
          states{Deck(n), Deck(n), Deck(n), Deck(n), Deck(n), Deck(n), Deck(n), Deck(n), Deck(n)},
          deadline(std::chrono::steady_clock::now() +
                   std::chrono::milliseconds(static_cast<int>(seconds * 1000))) {
        readers.fill(-1);
        for (int x = 0; x < a; ++x) {
            readers[sites[x]] = x;
            if (x != target)
                moves[x] = Move(held + x * n, n);
        }
        // Before the first target the known routes are reusable for every row.
        for (int m = 0; m < bodies; ++m) {
            Deck &deck = states[m];
            int at = begin[m];
            for (; at < cut[m] && text[at] != target; ++at) {
                int x = text[at];
                consistent &= base.observe(deck.slot(sites[x], n), cipher[at]);
                deck.step(moves[x], n);
            }
            first[m] = at;
        }
    }

    bool timeout() {
        if ((++calls & 4095) == 0 && std::chrono::steady_clock::now() >= deadline)
            capped = true;
        return capped;
    }

    bool suffix(int m, int at, Deck deck, Names names, const Deck *starts) {
        if (timeout())
            return false;
        for (; m < bodies; ++m, at = cut[m], deck = starts[m]) {
            for (; at < begin[m + 1]; ++at) {
                int glyph = cipher[at];
                if (names.slot[glyph] >= 0) {
                    int x = readers[deck.site(names.slot[glyph], n)];
                    if (x < 0)
                        return false;
                    deck.step(moves[x], n);
                    continue;
                }
                for (int x = 0; x < a && !capped; ++x) {
                    int from = deck.slot(sites[x], n);
                    if (names.glyph[from] >= 0)
                        continue;
                    Deck next = deck;
                    Names named = names;
                    named.observe(from, glyph);
                    next.step(moves[x], n);
                    if (suffix(m, at + 1, next, named, starts))
                        return true;
                }
                return false;
            }
            if (m + 1 == bodies)
                break;
        }
        return true;
    }

    bool accepts(const int *row, bool hidden) {
        if (timeout() || !consistent)
            return false;
        moves[target] = Move(row, n);
        Names names = base;
        auto starts = states;
        for (int m = 0; m < bodies; ++m) {
            Deck &deck = starts[m];
            for (int at = first[m]; at < cut[m]; ++at) {
                int x = text[at];
                if (!names.observe(deck.slot(sites[x], n), cipher[at]))
                    return false;
                deck.step(moves[x], n);
            }
        }
        return !hidden || suffix(0, cut[0], starts[0], names, starts.data());
    }
};

struct Enumerate {
    Scan &scan;
    int n, width, limit, term_count, *out;
    const uint8_t *allowed;
    const int *states, *terms;
    bool hidden;
    int count = 0, tried = 0, mandatory = 0, optional_count = 0;
    std::array<int, cards> row{}, optional{};
    std::array<int, 4> chosen{};

    bool agrees() const {
        if (term_count == 0)
            return true;
        Names names;
        for (int i = 0; i < term_count; ++i) {
            const int *term = terms + 3 * i;
            int old = Deck::wrap(row[term[0]] + 1, n);
            if (!names.observe(states[term[2] * n + old], term[1]))
                return false;
        }
        return true;
    }

    bool running() { return count <= limit && !scan.capped; }

    void visit(int size) {
        if (size == 1 || scan.timeout())
            return;
        auto image = chosen;
        std::sort(image.begin(), image.begin() + size);
        do {
            bool fits = true;
            for (int i = 0; i < size && fits; ++i)
                fits = chosen[i] != image[i] && allowed[chosen[i] * n + image[i]];
            if (!fits)
                continue;
            for (int i = 0; i < size; ++i)
                row[chosen[i]] = image[i];
            if (agrees()) {
                ++tried;
                if (scan.accepts(row.data(), hidden)) {
                    if (count < limit)
                        std::copy_n(row.begin(), n, out + count * n);
                    ++count;
                }
            }
            for (int i = 0; i < size; ++i)
                row[chosen[i]] = chosen[i];
        } while (running() && std::next_permutation(image.begin(), image.begin() + size));
    }

    void supports(int depth, int first, int need) {
        if (depth == need)
            return visit(need);
        for (int i = first; running() && i <= optional_count - (need - depth); ++i) {
            chosen[depth] = optional[i];
            supports(depth + 1, i + 1, need);
        }
    }

    void run() {
        if (!scan.consistent)
            return;
        for (int i = 0; i < n; ++i) {
            row[i] = i;
            const uint8_t *choices = allowed + i * n;
            if (!choices[i]) {
                if (mandatory == width)
                    return;
                chosen[mandatory++] = i;
            } else if (std::count(choices, choices + n, 1) > 1) {
                optional[optional_count++] = i;
            }
        }
        for (int size = mandatory; running() && size <= width; ++size)
            supports(mandatory, 0, size);
    }
};
} // namespace

extern "C" int ls1812_rows(int n, int a, int target, int bodies, int width, int limit,
                           const int *begin, const int *cut, const int *sites, const int *text,
                           const int *cipher, const int *held, const uint8_t *allowed,
                           const int *states, const int *terms, int term_count, bool hidden,
                           double seconds, int *output, int *tried) {
    if (n < 2 || n > cards || a < 1 || a > n || target < 0 || target >= a ||
        bodies < 1 || bodies > messages || width < 0 || width > 4 || limit < 1)
        return -1;
    Scan scan(n, a, target, bodies, begin, cut, sites, text, cipher, held, seconds);
    Enumerate listing{scan, n, width, limit, term_count, output, allowed, states, terms, hidden};
    listing.run();
    *tried = listing.tried;
    return scan.capped ? -2 : listing.count;
}
