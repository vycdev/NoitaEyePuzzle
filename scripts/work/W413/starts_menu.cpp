// Emit a local circular-capacity contradiction for each of the declared origins.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>

constexpr int period = 34;
constexpr int sites = 83;
constexpr int panels = 9;
using GlyphSet = unsigned __int128;
using Columns = std::array<GlyphSet, period>;
using Wire = std::array<Columns, panels>;
using Certificate = std::array<unsigned char, 4>;
using Counter = std::array<std::array<std::uint64_t, 4>, 4>;

int size(GlyphSet set) {
    return __builtin_popcountll(static_cast<std::uint64_t>(set))
        + __builtin_popcountll(static_cast<std::uint64_t>(set >> 64));
}

Wire read_wire() {
    Wire rows{};
    for (auto& row : rows) {
        int length;
        if (!(std::cin >> length) || length < 1) {
            throw std::runtime_error("missing payload length");
        }
        for (int i = 0; i < length; ++i) {
            int glyph;
            if (!(std::cin >> glyph) || glyph < 0 || glyph >= sites) {
                throw std::runtime_error("invalid payload glyph");
            }
            row[i % period] |= GlyphSet{1} << glyph;
        }
    }
    return rows;
}

struct Interval {
    int lower;
    int upper;
};

Interval limits(GlyphSet a, GlyphSet b, int width) {
    const auto both = size(a | b);
    const auto shared = size(a & b);
    return {std::max(0, both - width), shared == 0 ? sites / 2 : width - shared};
}

bool compatible(Interval a, Interval b, Interval c) {
    return (a.lower + b.lower <= c.upper && a.upper + b.upper >= c.lower)
        || (a.lower + c.lower <= b.upper && a.upper + c.upper >= b.lower)
        || (b.lower + c.lower <= a.upper && b.upper + c.upper >= a.lower)
        || (a.lower + b.lower + c.lower <= sites && a.upper + b.upper + c.upper >= sites);
}

Certificate test(const Columns& columns, int width) {
    std::array<int, period> counts{};
    for (int p = 0; p < period; ++p) {
        counts[p] = size(columns[p]);
        if (counts[p] > width) {
            return {1, static_cast<unsigned char>(p), 0, 0};
        }
    }
    std::array<unsigned char, period> order{};
    std::iota(order.begin(), order.end(), 0);
    const auto ranked = [&](int a, int b) {
        return counts[a] == counts[b] ? a < b : counts[a] > counts[b];
    };
    std::partial_sort(order.begin(), order.begin() + 3, order.end(), ranked);
    // With unrestricted reuse and each column no bigger than the bank, every
    // pair has a nonempty interval. A three-column contradiction can still occur.
    if (!compatible(limits(columns[order[0]], columns[order[1]], width),
                    limits(columns[order[0]], columns[order[2]], width),
                    limits(columns[order[1]], columns[order[2]], width))) {
        return {3, order[0], order[1], order[2]};
    }
    std::sort(order.begin(), order.end(), ranked);
    for (int i = 0; i < period - 2; ++i) {
        const auto a = order[i];
        for (int j = i + 1; j < period - 1; ++j) {
            const auto b = order[j];
            const auto ab = limits(columns[a], columns[b], width);
            for (int k = j + 1; k < period; ++k) {
                const auto c = order[k];
                if (!compatible(ab, limits(columns[a], columns[c], width), limits(columns[b], columns[c], width))) {
                    return {3, a, b, c};
                }
            }
        }
    }
    return {0, 0, 0, 0};
}

Columns add_panel(const Columns& columns, const Columns& row, int origin) {
    Columns updated = columns;
    for (int p = 0; p < period; ++p) {
        updated[(p + origin) % period] |= row[p];
    }
    return updated;
}

class Menu {
  public:
    Menu(const Wire& rows, std::ostream& out, int time_cap)
        : wire(rows), output(out), cap(time_cap), start(std::clock()) {}

    void fixed(const std::array<int, 3>& origins, int count) {
        if (!capped) {
            visit(wire[0], origins, count, 1, 0);
        }
    }

    void report() const {
        for (int count = 1; count <= 3; ++count) {
            std::cout << count;
            for (const auto value : totals[count]) {
                std::cout << ' ' << value;
            }
            std::cout << '\n';
        }
        std::cout << "cap " << capped << " cpu " << static_cast<double>(std::clock() - start) / CLOCKS_PER_SEC << '\n';
    }

  private:
    void visit(const Columns& columns, const std::array<int, 3>& origins,
               int count, int panel, unsigned int seen) {
        if (capped) {
            return;
        }
        if (panel == panels) {
            if (seen != (1U << (count - 1)) - 1) {
                return;
            }
            if ((completed & 4095) == 0 && std::clock() - start >= static_cast<std::clock_t>(cap) * CLOCKS_PER_SEC) {
                capped = true;
                return;
            }
            const auto cert = test(columns, 28);
            output.write(reinterpret_cast<const char*>(cert.data()), cert.size());
            if (!output) {
                throw std::runtime_error("could not write certificates");
            }
            ++totals[count][cert[0]];
            ++completed;
            return;
        }
        for (int choice = 0; choice < count; ++choice) {
            const auto next = choice == 0 ? seen : seen | (1U << (choice - 1));
            visit(add_panel(columns, wire[panel], origins[choice]), origins, count, panel + 1, next);
        }
    }

    const Wire& wire;
    std::ostream& output;
    int cap;
    std::clock_t start;
    Counter totals{};
    std::uint64_t completed = 0;
    bool capped = false;
};

int main(int argc, char** argv) {
    try {
        const std::string mode = argc > 1 ? argv[1] : "";
        if (mode == "single" && argc == 2) {
            int count;
            if (!(std::cin >> count)) {
                throw std::runtime_error("missing trial count");
            }
            while (count-- > 0) {
                const auto wire = read_wire();
                int width;
                std::cin >> width;
                Columns columns{};
                for (const auto& row : wire) {
                    int origin;
                    if (!(std::cin >> origin) || origin < 0 || origin >= period) {
                        throw std::runtime_error("invalid origin");
                    }
                    columns = add_panel(columns, row, origin);
                }
                std::cout << static_cast<int>(test(columns, width)[0]) << '\n';
            }
        } else if (mode == "menu" && argc == 4) {
            const auto wire = read_wire();
            std::ofstream out(argv[2], std::ios::binary);
            if (!out) {
                throw std::runtime_error("could not open certificate stream");
            }
            Menu menu(wire, out, std::stoi(argv[3]));
            menu.fixed({0, 0, 0}, 1);
            for (int a = 1; a < period; ++a) {
                menu.fixed({0, a, 0}, 2);
            }
            for (int a = 1; a < period; ++a) {
                for (int b = a + 1; b < period; ++b) {
                    menu.fixed({0, a, b}, 3);
                }
            }
            menu.report();
        } else {
            throw std::runtime_error("expected single or menu certificate_path cpu_cap");
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
