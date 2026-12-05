// Stream three-byte certificates from the JSON worker to the independent CSV verifier.
#define main earlier_main
#ifdef PRODUCER
#include "starts_menu.cpp"
#else
#include "starts_replay.cpp"
#endif
#undef main

constexpr std::uint64_t group_size = 46620;

#ifdef PRODUCER

class FourProducer {
  public:
    FourProducer(const Wire& rows, int budget)
        : wire(rows), began(std::clock()), deadline(began + static_cast<std::clock_t>(budget) * CLOCKS_PER_SEC) {}

    void group(const std::array<int, 4>& origins) {
        if (stopped) {
            return;
        }
        const auto initial = sent;
        visit(wire[0], origins, 1, 0);
        if (!stopped) {
            if (sent - initial != group_size) {
                throw std::runtime_error("producer lost an origin vector");
            }
            ++groups;
        }
    }

    void report() const {
        std::cerr << "groups " << groups << " vectors " << sent << " cap " << stopped
                  << " cpu " << static_cast<double>(std::clock() - began) / CLOCKS_PER_SEC << '\n';
        for (auto v : types) {
            std::cerr << v << ' ';
        }
        std::cerr << '\n';
    }

  private:
    void visit(const Columns& columns, const std::array<int, 4>& origins, int panel, unsigned int seen) {
        if (stopped) {
            return;
        }
        if (panel == panels) {
            if (seen != 7U) {
                return;
            }
            if ((sent & 4095) == 0 && std::clock() >= deadline) {
                stopped = true;
                return;
            }
            const auto cert = test(columns, 28);
            const std::uint32_t word = cert[0] | (std::uint32_t{cert[1]} << 2)
                | (std::uint32_t{cert[2]} << 8) | (std::uint32_t{cert[3]} << 14);
            const std::array<char, 3> encoded{static_cast<char>(word), static_cast<char>(word >> 8),
                                               static_cast<char>(word >> 16)};
            std::cout.write(encoded.data(), encoded.size());
            if (!std::cout) {
                stopped = true;
                return;
            }
            ++types[cert[0]];
            ++sent;
            return;
        }
        if (__builtin_popcount(7U ^ seen) > panels - panel) {
            return;
        }
        for (int d = 0; d < 4; ++d) {
            const unsigned int next = d == 0 ? seen : seen | (1U << (d - 1));
            visit(add_panel(columns, wire[panel], origins[d]), origins, panel + 1, next);
        }
    }

    const Wire& wire;
    std::clock_t began;
    std::clock_t deadline;
    std::array<std::uint64_t, 4> types{};
    std::uint64_t sent = 0;
    int groups = 0;
    bool stopped = false;
};

#else

class FourVerifier {
  public:
    FourVerifier(const Local& counts, int budget)
        : local(counts), banks(28), started(std::clock()),
          deadline(started + static_cast<std::clock_t>(budget) * CLOCKS_PER_SEC) {}

    void group(const std::array<int, 4>& labels) {
        if (incomplete) {
            return;
        }
        const auto initial = checked;
        for (unsigned int word = 0; word < (1U << 16); ++word) {
            Origins sequence{};
            unsigned int seen = 0;
            auto digits = word;
            for (int p = panel_count - 1; p >= 1; --p) {
                const auto code = digits & 3U;
                seen |= 1U << code;
                sequence[p] = labels[code];
                digits >>= 2;
            }
            if ((seen & 14U) != 14U) {
                continue;
            }
            if ((checked & 4095) == 0 && std::clock() >= deadline) {
                incomplete = true;
                return;
            }
            std::array<unsigned char, 3> encoded{};
            if (!std::cin.read(reinterpret_cast<char*>(encoded.data()), encoded.size())) {
                if (std::cin.gcount() != 0) {
                    throw std::runtime_error("incomplete three-byte record");
                }
                incomplete = true;
                return;
            }
            const std::uint32_t record = encoded[0] | (std::uint32_t{encoded[1]} << 8)
                | (std::uint32_t{encoded[2]} << 16);
            if ((record >> 20) != 0) {
                throw std::runtime_error("reserved certificate bits are set");
            }
            const Certificate cert{static_cast<unsigned char>(record & 3U),
                static_cast<unsigned char>((record >> 2) & 63U),
                static_cast<unsigned char>((record >> 8) & 63U),
                static_cast<unsigned char>((record >> 14) & 63U)};
            const bool valid = cert[0] == 0 ? independent_test(local, sequence, banks, 28) == 0
                                            : checked_failure(local, sequence, banks, cert, 28);
            if (!valid) {
                throw std::runtime_error("failed four-origin certificate " + std::to_string(checked));
            }
            ++types[cert[0]];
            ++checked;
        }
        if (checked - initial != group_size) {
            throw std::runtime_error("verifier lost an origin vector");
        }
        ++groups;
    }

    void report() const {
        if (!incomplete && std::cin.peek() != std::char_traits<char>::eof()) {
            throw std::runtime_error("trailing bytes in four-origin stream");
        }
        std::cerr << "groups " << groups << " vectors " << checked << " cap " << incomplete
                  << " cpu " << static_cast<double>(std::clock() - started) / CLOCKS_PER_SEC << '\n';
        for (auto v : types) {
            std::cerr << v << ' ';
        }
        std::cerr << '\n';
    }

  private:
    const Local& local;
    Banks banks;
    std::clock_t started;
    std::clock_t deadline;
    std::array<std::uint64_t, 4> types{};
    std::uint64_t checked = 0;
    int groups = 0;
    bool incomplete = false;
};

#endif

int main(int argc, char** argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        if (argc != 3) {
            throw std::runtime_error("expected data_file cpu_cap");
        }
        std::ifstream input(argv[1]);
        if (!input) {
            throw std::runtime_error("missing independent input");
        }
        auto* standard_input = std::cin.rdbuf(input.rdbuf());
#ifdef PRODUCER
        const Wire wire = read_wire();
        std::cin.rdbuf(standard_input);
        FourProducer process(wire, std::stoi(argv[2]));
        constexpr int clock = period;
#else
        const Local local = read_local();
        std::cin.rdbuf(standard_input);
        FourVerifier process(local, std::stoi(argv[2]));
        constexpr int clock = phase_count;
#endif
        for (int a = 1; a < clock; ++a) {
            for (int b = a + 1; b < clock; ++b) {
                for (int c = b + 1; c < clock; ++c) {
                    process.group({0, a, b, c});
                }
            }
        }
        process.report();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
