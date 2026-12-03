// Independent direct source-window replay for W198. No bitset operations.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

namespace {

constexpr int size = 83;

struct Wire {
    int index;
    int glyph;
    int shift;
    int site;

    bool fixed() const { return index < 0; }
};

struct Disk {
    std::array<int, size> chart;
    std::vector<Wire> wires;
};

struct Relation {
    int left;
    int right;
    bool equal;
};

struct Counts {
    int legal = 0;
    int minimum = 0;
    int first = -1;

    explicit Counts(const std::vector<std::uint16_t>& violations) {
        minimum = *std::min_element(violations.begin(), violations.end());
        for (std::size_t start = 0; start < violations.size(); ++start) {
            if (violations[start] == 0) {
                if (first < 0) {
                    first = static_cast<int>(start);
                }
                ++legal;
            }
        }
    }
};

Counts geometry(const std::string& text, int starts, const std::vector<Wire>& wires) {
    std::vector<std::uint16_t> violations(starts);
    for (std::size_t j = 1; j < wires.size(); ++j) {
        const auto& left = wires[j - 1];
        const auto& right = wires[j];
        if (left.fixed() || right.fixed() || left.site != right.site) {
            continue;
        }
        for (int start = 0; start < starts; ++start) {
            violations[start] += text[start + left.index] == text[start + right.index];
        }
    }
    return Counts(violations);
}

std::vector<Relation> relations(const std::vector<Wire>& wires) {
    std::vector<Relation> tests;
    for (std::size_t j = 0; j < wires.size(); ++j) {
        const auto& right = wires[j];
        if (right.fixed()) {
            continue;
        }
        for (std::size_t i = 0; i < j; ++i) {
            const auto& left = wires[i];
            if (!left.fixed() && left.site == right.site) {
                tests.push_back({left.index, right.index, left.glyph == right.glyph});
            }
        }
    }
    return tests;
}

void print_shape(const std::string& text, int starts, const std::vector<Relation>& tests) {
    int legal = 0;
    int first = -1;
    int latest_failure = 0;
    for (int start = 0; start < starts; ++start) {
        auto failure = std::find_if(tests.begin(), tests.end(), [&](const Relation& test) {
            return (text[start + test.left] == text[start + test.right]) != test.equal;
        });
        if (failure == tests.end()) {
            if (first < 0) {
                first = start;
            }
            ++legal;
        } else {
            latest_failure = std::max(latest_failure, failure->right + 1);
        }
    }
    std::cout << ' ' << legal << ' ' << (legal == 0 ? latest_failure : 0) << ' ' << first;
}

Counts literal(const std::string& text, int starts, const Disk& disk) {
    std::array<std::vector<std::uint8_t>, size> by_shift;
    std::vector<const std::uint8_t*> streams;
    for (const auto& wire : disk.wires) {
        if (wire.fixed()) {
            streams.push_back(nullptr);
            continue;
        }
        auto& current = by_shift[(wire.shift + size) % size];
        if (current.empty()) {
            current.reserve(text.size());
            for (const unsigned char rank : text) {
                current.push_back(static_cast<std::uint8_t>((disk.chart[rank] + wire.shift + size) % size));
            }
        }
        streams.push_back(current.data() + wire.index);
    }

    std::vector<std::uint16_t> violations(starts);
    for (std::size_t i = 1; i < streams.size(); ++i) {
        const auto* left = streams[i - 1];
        const auto* right = streams[i];
        if (left && right) {
            for (int start = 0; start < starts; ++start) {
                violations[start] += left[start] == right[start];
            }
        } else if (left) {
            const int fixed = disk.wires[i].glyph;
            for (int start = 0; start < starts; ++start) {
                violations[start] += left[start] == fixed;
            }
        } else if (right) {
            const int fixed = disk.wires[i - 1].glyph;
            for (int start = 0; start < starts; ++start) {
                violations[start] += right[start] == fixed;
            }
        } else if (disk.wires[i - 1].glyph == disk.wires[i].glyph) {
            for (auto& count : violations) {
                ++count;
            }
        }
    }
    return Counts(violations);
}

}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int length, variants, chapters;
    if (!(std::cin >> length >> variants >> chapters) || length < 1 || variants < 1 || chapters < 1) {
        return 2;
    }
    std::vector<Disk> disks(variants);
    for (auto& disk : disks) {
        for (auto& rank : disk.chart) {
            std::cin >> rank;
        }
        int width;
        std::cin >> width;
        disk.wires.resize(width);
        for (auto& wire : disk.wires) {
            std::cin >> wire.index >> wire.glyph >> wire.shift >> wire.site;
        }
    }
    auto shape = relations(disks[0].wires);
    for (int chapter = 0; chapter < chapters; ++chapter) {
        std::string text;
        if (!(std::cin >> text) || static_cast<int>(text.size()) < length) {
            return 3;
        }
        for (auto& symbol : text) {
            symbol -= '!';
        }
        const int starts = static_cast<int>(text.size()) - length + 1;
        auto repeats = geometry(text, starts, disks[0].wires);
        std::cout << repeats.legal << ' ' << repeats.minimum;
        print_shape(text, starts, shape);
        for (const auto& disk : disks) {
            const auto counts = literal(text, starts, disk);
            std::cout << ' ' << counts.legal << ' ' << counts.minimum << ' ' << counts.first;
        }
        std::cout << '\n';
    }
}
