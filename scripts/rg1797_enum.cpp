// Exhaustive W4 support enumeration for the supplied-prefix puzzle.
#include <algorithm>
#include <array>
#include <cstdint>

namespace {
constexpr int max_cards = 83;

struct Enumeration {
    int n, width, limit, term_count;
    const uint8_t *allowed;
    const int *states, *terms;
    int *output;
    int count = 0;
    int mandatory_count = 0;
    int optional_count = 0;
    std::array<int, 4> chosen{};
    std::array<int, max_cards> optional{}, row{};

    bool agrees() const {
        if (!term_count)
            return true;
        std::array<int, max_cards> glyph_to_slot, slot_to_glyph;
        glyph_to_slot.fill(-1);
        slot_to_glyph.fill(-1);
        for (int i = 0; i < term_count; ++i) {
            const int *term = terms + 3 * i;
            const int dest = term[0];
            const int glyph = term[1];
            const int slot = states[term[2] * n + (row[dest] + 1) % n];
            if ((glyph_to_slot[glyph] >= 0 && glyph_to_slot[glyph] != slot) ||
                (slot_to_glyph[slot] >= 0 && slot_to_glyph[slot] != glyph))
                return false;
            glyph_to_slot[glyph] = slot;
            slot_to_glyph[slot] = glyph;
        }
        return true;
    }

    void visit(int size) {
        if (size == 1)
            return;
        auto images = chosen;
        std::sort(images.begin(), images.begin() + size);
        do {
            bool fits = true;
            for (int i = 0; i < size; ++i) {
                const int dest = chosen[i];
                const int src = images[i];
                if (dest == src || !allowed[dest * n + src]) {
                    fits = false;
                    break;
                }
            }
            if (fits) {
                for (int i = 0; i < size; ++i)
                    row[chosen[i]] = images[i];
                if (agrees()) {
                    if (output && count < limit)
                        std::copy_n(row.begin(), n, output + n * count);
                    ++count;
                }
                for (int i = 0; i < size; ++i)
                    row[chosen[i]] = chosen[i];
            }
        } while (count <= limit && std::next_permutation(images.begin(), images.begin() + size));
    }

    void supports(int depth, int first, int size) {
        if (depth == size)
            return visit(size);
        for (int i = first; count <= limit && i <= optional_count - (size - depth); ++i) {
            chosen[depth] = optional[i];
            supports(depth + 1, i + 1, size);
        }
    }

    int run() {
        for (int dest = 0; dest < n; ++dest) {
            row[dest] = dest;
            const uint8_t *domain = allowed + dest * n;
            if (!domain[dest]) {
                if (mandatory_count == width)
                    return 0;
                chosen[mandatory_count++] = dest;
            } else if (std::count(domain, domain + n, 1) > 1) {
                optional[optional_count++] = dest;
            }
        }
        for (int size = mandatory_count; count <= limit && size <= width; ++size)
            supports(mandatory_count, 0, size);
        return count;
    }
};
}  // namespace

extern "C" int rg1797_rows(int n, int width, int limit, const uint8_t *allowed,
                           const int *states, const int *terms, int term_count, int *output) {
    if (n < 1 || n > max_cards || width < 0 || width > 4 || limit < 1)
        return -1;
    Enumeration search{n, width, limit, term_count, allowed, states, terms, output};
    return search.run();
}
