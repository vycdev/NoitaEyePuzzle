// Independent full-domain check in the historical absolute slot coordinates.
// Trial decks are represented by a relabeling of the unmodified physical deck.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int size = 83;
constexpr int names = 30;
using Deck = std::array<unsigned char, size>;
using Slots = std::array<int, size>;
using Action = std::array<int, 2>;
using Witness = std::array<int, 3>;
using Counts = std::array<int, 5>;

struct Step {
    Deck where{};
    Deck advanced{};
    int glyph, base_name;
};

struct Trace {
    Slots advance{}, phi{}, bank{}, masked{};
    std::array<int, names> read{};
    std::array<Action, names> actions{};
    std::vector<std::vector<Step>> bodies;
    std::string truth;
    int start, width, all_sites;
    double cap;

    Trace() {
        int n_bodies;
        std::cin >> n_bodies >> start >> width >> all_sites >> cap;
        std::vector<int> lengths(n_bodies);
        for (int& length : lengths) std::cin >> length;
        for (int i = 0; i < size; ++i) {
            int destination;
            std::cin >> destination;
            advance.at(destination) = i;
        }
        int p = 0;
        for (int i = 0; i < size; ++i) {
            phi[p] = i;
            p = advance[p];
        }
        bank.fill(-1);
        for (int i = 0; i < names; ++i) {
            std::cin >> read[i];
            bank.at(read[i]) = i;
        }
        masked.fill(-1);
        for (int i = 0; i < 5; ++i) {
            int name;
            std::cin >> name;
            masked.at(phi[read.at(name)]) = i;
        }
        for (auto& action : actions) std::cin >> action[0] >> action[1];
        for (int length : lengths) {
            bodies.emplace_back();
            Deck deck{};
            std::iota(deck.begin(), deck.end(), 0);
            for (int i = 0; i < length; ++i) {
                Step step;
                std::cin >> step.glyph;
                for (int p = 0; p < size; ++p) {
                    step.where[deck[p]] = p;
                    step.advanced[advance[p]] = deck[p];
                }
                int position = step.where.at(step.glyph);
                step.base_name = bank[position];
                if (step.base_name < 0) throw std::runtime_error("physical key missed the bank");
                truth.push_back(phi[position]);
                deck = step.advanced;
                const auto& action = actions.at(step.base_name);
                if (action[0] >= 0) std::swap(deck[action[0]], deck[action[1]]);
                bodies.back().push_back(step);
            }
        }
        if (!std::cin || n_bodies != 9 || start < 0 || start + width > lengths[0])
            throw std::runtime_error("bad reference packet");
    }

    bool legal(int name, const Action& move) const {
        int guarded = advance[read[name]];
        for (int read_position : read) {
            int endpoint = read_position;
            if (endpoint == move[0]) endpoint = move[1];
            else if (endpoint == move[1]) endpoint = move[0];
            if (guarded == endpoint) return false;
        }
        return true;
    }

    bool trial(int name, const Action& move, std::string& tokens) const {
        tokens.clear();
        for (const auto& body : bodies) {
            Deck label{}, inverse{};
            std::iota(label.begin(), label.end(), 0);
            inverse = label;
            const auto update = [&label, &inverse](const Deck& advanced, const Action& move) {
                if (move[0] < 0) return;
                unsigned char a = advanced[move[0]];
                unsigned char b = advanced[move[1]];
                std::swap(label[a], label[b]);
                inverse[label[a]] = a;
                inverse[label[b]] = b;
            };
            for (const auto& step : body) {
                int position = step.where[inverse[step.glyph]];
                int trial_name = bank[position];
                if (trial_name < 0) return false;
                tokens.push_back(phi[position]);
                const auto& after = trial_name == name ? move : actions[trial_name];
                const auto& before = actions[step.base_name];
                if (after != before) {
                    update(step.advanced, after);
                    update(step.advanced, before);
                }
            }
        }
        return true;
    }

    Counts count(const std::string& vector) const {
        Counts result{};
        for (int i = start; i < start + width; ++i) {
            int hidden = masked[static_cast<unsigned char>(vector[i])];
            if (hidden >= 0) ++result[hidden];
        }
        return result;
    }

    std::string crop(const std::string& vector) const {
        return vector.substr(start, width);
    }

    Witness canonical(int name, const Action& endpoints) const {
        int site = phi[read[name]];
        if (endpoints[0] == -1) return {site, -1, -1};
        int a = phi[endpoints[0]], b = phi[endpoints[1]];
        return {site, std::min(a, b), std::max(a, b)};
    }
};

double elapsed(std::clock_t begin) {
    return static_cast<double>(std::clock() - begin) / CLOCKS_PER_SEC;
}

void hex(const std::string& vector) {
    const char* digits = "0123456789abcdef";
    for (unsigned char site : vector) std::cout << digits[site / 16] << digits[site % 16];
}
}

int main() {
    const auto start = std::clock();
    Trace trace;
    std::vector<int> active;
    for (int n = 0; n < names; ++n)
        if (trace.actions[n][0] >= 0) active.push_back(n);
    std::sort(active.begin(), active.end(), [&](int a, int b) {
        return trace.phi[trace.read[a]] < trace.phi[trace.read[b]];
    });
    if (!trace.all_sites && active.size() > 1) active.resize(1);
    const int first = active.empty() ? size : trace.phi[trace.read[active.front()]];
    bool complete = true;
    std::size_t tried = 0, covered = 0;
    std::string tokens;
    tokens.reserve(trace.truth.size());
    std::map<std::string, Witness> catalogue;
    const auto record = [&](int name, const Action& move) {
        if (elapsed(start) >= trace.cap) {
            complete = false;
            return;
        }
        if (move == trace.actions[name] || !trace.legal(name, move)) return;
        ++tried;
        if (!trace.trial(name, move, tokens)) return;
        ++covered;
        if (tokens == trace.truth) return;
        auto witness = trace.canonical(name, move);
        auto [position, fresh] = catalogue.try_emplace(tokens, witness);
        if (!fresh && witness < position->second) position->second = witness;
    };
    for (int name : active) {
        if (!complete) break;
        // The independent enumeration uses reverse endpoint order in absolute slots.
        for (int b = size - 1; b >= 1 && complete; --b)
            for (int a = b - 1; a >= 0 && complete; --a) record(name, {a, b});
        if (complete) record(name, {-1, -1});
    }
    const auto wanted = trace.count(trace.truth);
    std::map<std::string, int> crops{{trace.crop(trace.truth), 1}};
    std::size_t matched = 0;
    for (const auto& [vector, witness] : catalogue) {
        if (trace.count(vector) != wanted) continue;
        ++matched;
        ++crops[trace.crop(vector)];
    }
    std::cout << complete << ' ' << first << ' ' << tried << ' ' << covered << ' ' << catalogue.size() << ' '
              << matched << ' ' << crops.size() << ' ' << crops.at(trace.crop(trace.truth)) << ' '
              << std::setprecision(9) << elapsed(start) << '\n';
    hex(trace.truth);
    std::cout << '\n';
    for (const auto& [vector, witness] : catalogue) {
        if (trace.count(vector) != wanted) continue;
        std::cout << witness[0] << ' ' << witness[1] << ' ' << witness[2] << ' ';
        hex(vector);
        std::cout << '\n';
    }
}
