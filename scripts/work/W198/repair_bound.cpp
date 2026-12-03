// Source-window edit lower bounds. No substitution maps are constructed.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

namespace {

constexpr int symbols = 83;
constexpr std::array<int, 3> budgets{2, 4, 8};

struct Site {
    std::string glyphs;
    int start;
    int width;
    std::array<int, 256> target{};

    Site(std::string row, int offset)
        : glyphs(std::move(row)), start(offset), width(static_cast<int>(glyphs.size())) {
        std::array<int, symbols> counts{};
        for (const unsigned char glyph : glyphs) {
            ++target[++counts[glyph]];
        }
    }
};

struct Rolling {
    const Site& site;
    std::array<int, symbols> frequency{};
    std::array<int, 256> tail{};
    int distance = 0;

    Rolling(const Site& shape, const std::string& text, int start) : site(shape) {
        for (int i = 0; i < site.width; ++i) {
            ++tail[++frequency[static_cast<unsigned char>(text[start + site.start + i])]];
        }
        for (int i = 1; i <= site.width; ++i) {
            distance += std::abs(tail[i] - site.target[i]);
        }
    }

    void adjust(int count, int change) {
        distance -= std::abs(tail[count] - site.target[count]);
        tail[count] += change;
        distance += std::abs(tail[count] - site.target[count]);
    }

    void advance(unsigned char leaving, unsigned char arriving) {
        if (leaving != arriving) {
            adjust(frequency[leaving]--, -1);
            adjust(++frequency[arriving], 1);
        }
    }
};

int refine(const Site& site, const std::string& text, int start, int histogram) {
    std::array<std::array<unsigned char, symbols>, symbols> joint{};
    std::array<int, symbols> largest_by_glyph{};
    std::array<int, symbols> largest_by_letter{};
    int kept_by_glyph = 0;
    int kept_by_letter = 0;
    for (int i = 0; i < site.width; ++i) {
        const unsigned char glyph = site.glyphs[i];
        const unsigned char letter = text[start + site.start + i];
        const int joined = ++joint[glyph][letter];
        if (joined > largest_by_glyph[glyph]) {
            ++largest_by_glyph[glyph];
            ++kept_by_glyph;
        }
        if (joined > largest_by_letter[letter]) {
            ++largest_by_letter[letter];
            ++kept_by_letter;
        }
    }
    return std::max({histogram, site.width - kept_by_glyph, site.width - kept_by_letter});
}

void decode_ranks(std::string& input) {
    for (auto& symbol : input) {
        symbol -= '!';
    }
}

}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int site_count, chapter_count;
    if (!(std::cin >> site_count >> chapter_count) || site_count <= 0 || chapter_count <= 0) {
        return 2;
    }
    std::vector<Site> sites;
    int length = 0;
    for (int i = 0; i < site_count; ++i) {
        std::string glyphs;
        std::cin >> glyphs;
        decode_ranks(glyphs);
        sites.emplace_back(std::move(glyphs), length);
        length += sites.back().width;
    }

    for (int chapter = 0; chapter < chapter_count; ++chapter) {
        std::string text;
        std::cin >> text;
        decode_ranks(text);
        const int candidates = static_cast<int>(text.size()) - length + 1;
        if (candidates < 1) {
            return 3;
        }
        int samples;
        std::cin >> samples;
        std::vector<int> offsets(samples);
        for (auto& offset : offsets) {
            std::cin >> offset;
        }
        std::vector<Rolling> counters;
        for (const auto& site : sites) {
            counters.emplace_back(site, text, 0);
        }
        int least = length + 1;
        int least_histogram = length + 1;
        int witness = -1;
        int refined = 0;
        std::array<int, budgets.size()> surviving{};
        for (int start = 0; start < candidates; ++start) {
            int histogram = 0;
            for (const auto& counter : counters) {
                histogram += counter.distance / 2;
            }
            least_histogram = std::min(histogram, least_histogram);
            if (histogram < least || histogram <= budgets.back()) {
                ++refined;
                int bound = 0;
                for (const auto& counter : counters) {
                    bound += refine(counter.site, text, start, counter.distance / 2);
                }
                if (bound < least) {
                    least = bound;
                    witness = start;
                }
                for (std::size_t j = 0; j < budgets.size(); ++j) {
                    surviving[j] += bound <= budgets[j];
                }
            }
            if (start + 1 < candidates) {
                for (auto& counter : counters) {
                    int from = start + counter.site.start;
                    counter.advance(text[from], text[from + counter.site.width]);
                }
            }
        }
        std::cout << candidates << ' ' << least << ' ' << witness << ' ' << least_histogram << ' ' << refined;
        for (const auto count : surviving) {
            std::cout << ' ' << count;
        }
        for (const int start : offsets) {
            int histogram = 0;
            int bound = 0;
            for (const auto& site : sites) {
                const int site_histogram = Rolling(site, text, start).distance / 2;
                histogram += site_histogram;
                bound += refine(site, text, start, site_histogram);
            }
            std::cout << ' ' << histogram << ' ' << bound;
        }
        std::cout << '\n';
    }
}
