#include <array>
#include <climits>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

constexpr int alphabet_limit = 83;
constexpr int max_depth = 7;

struct State {
    // Consecutive source/target bytes, in ascending source order.
    std::string action;
    std::array<int, max_depth> word{};
    int last = -1;
    std::uint64_t multiplicity = 1;
};

struct Generator {
    int signed_id;
    std::array<int, alphabet_limit> image;
};

double cpu_seconds(std::clock_t start) {
    return static_cast<double>(std::clock() - start) / CLOCKS_PER_SEC;
}

void print_witness(const State* state, int depth, const std::vector<Generator>& generators) {
    if (state == nullptr) {
        std::cout << "null";
        return;
    }

    std::cout << "{\"word\":[";
    for (int i = 0; i < depth; ++i) {
        if (i > 0) {
            std::cout << ',';
        }
        std::cout << generators[state->word[i]].signed_id;
    }
    std::cout << "],\"action\":[";
    for (std::size_t i = 0; i < state->action.size(); i += 2) {
        if (i > 0) {
            std::cout << ',';
        }
        std::cout << '[' << static_cast<int>(state->action[i]) << ','
                  << static_cast<int>(state->action[i + 1]) << ']';
    }
    std::cout << "]}";
}

bool obstructs(const std::string& action) {
    int fixed = 0;
    bool moved = false;
    for (std::size_t i = 0; i < action.size(); i += 2) {
        if (action[i] == action[i + 1]) {
            ++fixed;
        } else {
            moved = true;
        }
    }
    return fixed >= 2 && moved;
}

std::vector<Generator> read_generators(int alphabet, int count) {
    std::vector<Generator> generators;
    int previous_id = -1;
    for (int i = 0; i < count; ++i) {
        int id = -1;
        int arrows = -1;
        std::cin >> id >> arrows;
        if (id <= previous_id || id > (INT_MAX - 1) / 2 || arrows < 0 || arrows > alphabet) {
            throw std::runtime_error("invalid map ID or support");
        }
        previous_id = id;
        Generator forward{2 * id, {}};
        Generator inverse{2 * id + 1, {}};
        forward.image.fill(-1);
        inverse.image.fill(-1);
        for (int arrow = 0; arrow < arrows; ++arrow) {
            int x = -1;
            int y = -1;
            std::cin >> x >> y;
            if (x < 0 || x >= alphabet || y < 0 || y >= alphabet ||
                forward.image[x] != -1 || inverse.image[y] != -1) {
                throw std::runtime_error("map is not a partial injection on the declared alphabet");
            }
            forward.image[x] = y;
            inverse.image[y] = x;
        }
        generators.push_back(forward);
        generators.push_back(inverse);
    }
    if (!std::cin) {
        throw std::runtime_error("invalid map stream");
    }
    return generators;
}

int search(int alphabet, const std::vector<Generator>& generators, double cap) {
    State identity;
    for (int x = 0; x < alphabet; ++x) {
        identity.action.push_back(static_cast<char>(x));
        identity.action.push_back(static_cast<char>(x));
    }
    std::vector<State> layer{std::move(identity)};
    const auto start = std::clock();
    int completed = 0;
    bool capped = false;
    std::cout << "{\"depths\":[";
    for (int depth = 1; depth <= max_depth; ++depth) {
        std::vector<State> next;
        std::unordered_map<std::string, std::size_t> seen;
        std::uint64_t transitions = 0;
        std::uint64_t attempts = 0;
        for (const State& state : layer) {
            for (std::size_t j = 0; j < generators.size(); ++j) {
                const int letter = static_cast<int>(j);
                if (state.last >= 0 && (state.last ^ 1) == letter) {
                    continue;
                }
                ++transitions;
                attempts += state.multiplicity;
                if ((transitions & 255) == 0 && cpu_seconds(start) >= cap) {
                    capped = true;
                    break;
                }
                std::string result;
                for (std::size_t i = 0; i < state.action.size(); i += 2) {
                    const int image = generators[j].image[state.action[i + 1]];
                    if (image >= 0) {
                        result.push_back(state.action[i]);
                        result.push_back(static_cast<char>(image));
                    }
                }
                if (result.size() < 6) {
                    continue;
                }
                // The last signed letter determines the available next letters.
                // An identical action then has the same suffixes and outcomes.
                std::string key = result;
                key.push_back(static_cast<char>(letter));
                const auto [hit, inserted] = seen.try_emplace(std::move(key), next.size());
                if (!inserted) {
                    next[hit->second].multiplicity += state.multiplicity;
                    continue;
                }
                State child{std::move(result), state.word, letter, state.multiplicity};
                child.word[depth - 1] = letter;
                next.push_back(std::move(child));
            }
            if (capped) {
                break;
            }
        }
        if (capped || cpu_seconds(start) >= cap) {
            capped = true;
            break;
        }
        std::uint64_t supported = 0;
        std::uint64_t obstructions = 0;
        const State* first = nullptr;
        for (const State& state : next) {
            supported += state.multiplicity;
            if (obstructs(state.action)) {
                obstructions += state.multiplicity;
                if (first == nullptr) {
                    first = &state;
                }
            }
        }
        if (cpu_seconds(start) >= cap) {
            capped = true;
            break;
        }
        if (completed > 0) {
            std::cout << ',';
        }
        std::cout << "{\"depth\":" << depth
                  << ",\"prefix_attempts\":" << attempts
                  << ",\"transitions\":" << transitions
                  << ",\"supported\":" << supported
                  << ",\"obstructions\":" << obstructions
                  << ",\"distinct_states\":" << next.size()
                  << ",\"first\":";
        print_witness(first, depth, generators);
        std::cout << '}';
        layer = std::move(next);
        completed = depth;
    }
    std::cout << "],\"complete_length\":" << completed
              << ",\"capped\":" << (capped ? "true" : "false")
              << ",\"cpu_seconds\":" << cpu_seconds(start) << "}\n";
    return 0;
}

}  // namespace

int main(int argc, char** argv) {
    try {
        int alphabet = 0;
        int count = 0;
        std::cin >> alphabet >> count;
        const double cap = argc == 2 ? std::atof(argv[1]) : 1200;
        if (alphabet < 3 || alphabet > alphabet_limit || count < 1 || count > 18 || !(cap > 0)) {
            throw std::runtime_error("invalid alphabet, map count, or CPU cap");
        }
        return search(alphabet, read_generators(alphabet, count), cap);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
