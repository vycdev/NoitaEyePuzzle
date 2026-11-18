// Exact monochrome/alpha glyph masks for Noita's static puzzle art.
#include <array>
#include <cstdint>
#include <vector>

namespace {
struct Glyph {
    int width, height, anchor;
    std::vector<std::array<int, 3>> cells;
};

struct Matcher {
    std::vector<Glyph> glyphs;
    std::array<std::vector<int>, 512> index;
};

struct Hit {
    int glyph, x, y, mode;
    uint32_t ink;
};

using Callback = void (*)(const Hit*, int, void*);

template<class Same>
bool match(const Glyph& glyph, int x, int y, int width, int height, Same same) {
    if (x < 0 || x + glyph.width > width || y + glyph.height > height)
        return false;
    for (const auto& cell : glyph.cells)
        if (same(x + cell[0], y + cell[1]) != bool(cell[2]))
            return false;
    return true;
}

template<int Mode>
void search(const Matcher& matcher, const uint32_t* pixels, int width, int height,
            std::vector<Hit>& hits) {
    auto value = [](uint32_t pixel) {
        if constexpr (Mode == 1)
            return uint32_t(bool(pixel >> 24));
        return pixel;
    };
    for (int y = 0; y < height; ++y) {
        for (int x = 0; x < width; ++x) {
            uint32_t ink = value(pixels[y * width + x]);
            auto same = [&](int a, int b) {
                return a >= 0 && a < width && b >= 0 && b < height
                    && value(pixels[b * width + a]) == ink;
            };
            if (same(x - 1, y) || same(x, y - 1))
                continue;
            int signature = 0;
            for (int dy = 0; dy < 3; ++dy)
                for (int dx = 0; dx < 3; ++dx)
                    signature |= int(same(x + dx, y + dy)) << (3 * dy + dx);
            for (int id : matcher.index[signature]) {
                const Glyph& glyph = matcher.glyphs[id];
                int left = x - glyph.anchor;
                if (match(glyph, left, y, width, height, same))
                    hits.push_back({id, left, y, Mode, ink});
            }
        }
    }
}
}

extern "C" {
Matcher* new_matcher() { return new Matcher; }

void delete_matcher(Matcher* matcher) { delete matcher; }

void add_glyph(Matcher* matcher, const uint8_t* mask, int width, int height) {
    int anchor = 0;
    while (anchor < width && !mask[anchor])
        ++anchor;
    Glyph glyph{width, height, anchor, {}};
    // Check all foreground before the moat and interior background.
    for (int expected : {1, 0})
        for (int y = -1; y <= height; ++y)
            for (int x = -1; x <= width; ++x) {
                bool ink = x >= 0 && x < width && y >= 0 && y < height && mask[y * width + x];
                if (ink == bool(expected))
                    glyph.cells.push_back({x, y, expected});
            }
    int known = 0, key = 0;
    for (int dy = 0; dy < 3; ++dy)
        for (int dx = 0; dx < 3; ++dx) {
            int x = anchor + dx;
            int bit = 1 << (3 * dy + dx);
            if (x <= width && dy <= height)
                known |= bit;
            if (x < width && dy < height && mask[dy * width + x])
                key |= bit;
        }
    int id = int(matcher->glyphs.size());
    for (int bucket = 0; bucket < 512; ++bucket)
        if ((bucket & known) == key)
            matcher->index[bucket].push_back(id);
    matcher->glyphs.push_back(std::move(glyph));
}

void find_glyphs(const Matcher* matcher, const uint32_t* pixels, int width, int height,
                 bool scan_alpha, Callback report, void* context) {
    std::vector<Hit> hits;
    search<0>(*matcher, pixels, width, height, hits);
    if (scan_alpha)
        search<1>(*matcher, pixels, width, height, hits);
    report(hits.data(), int(hits.size()), context);
}
}
