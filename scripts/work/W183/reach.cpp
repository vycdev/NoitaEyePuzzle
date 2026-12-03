// Forward reachability on the positions of at most three active cards.
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>

struct Event {
    int active, label;
    std::vector<int> ranks;
};

struct Trace {
    int state, previous, before, rank;
};

struct Cap {};

uint64_t mix(uint64_t value) {
    value += 0x9e3779b97f4a7c15ULL;
    value = (value ^ (value >> 30)) * 0xbf58476d1ce4e5b9ULL;
    value = (value ^ (value >> 27)) * 0x94d049bb133111ebULL;
    return value ^ (value >> 31);
}

class Reachability {
public:
    Reachability(int cards, int labels, const std::vector<Event>& events, std::clock_t deadline)
        : cards(cards), labels(labels), events(events), deadline(deadline),
          strides{1, cards + 1, (cards + 1) * (cards + 1)},
          seen(strides[labels - 1] * (cards + 1), -1), moved(cards) {
        for (int q = 0; q < cards; ++q) {
            for (int pos = 0; pos < cards; ++pos) {
                moved[q][pos + 1] = ((pos <= q ? q - pos : pos) + 1) % cards + 1;
            }
        }
    }

    void run() {
        layers.push_back({{0, -1, 0, -1}});
        for (index = 0; index < static_cast<int>(events.size()); ++index) {
            try {
                step();
            } catch (const Cap&) {
                layers.pop_back();
                write('C');
                return;
            }
            if (layers.back().empty()) {
                write('N');
                return;
            }
        }
        write('Y');
    }

private:
    int cards, labels;
    const std::vector<Event>& events;
    std::clock_t deadline;
    std::array<int, 3> strides;
    std::vector<int> seen;
    std::vector<std::array<int, 84>> moved;
    std::vector<std::vector<Trace>> layers;
    int index = 0, parent = 0, keep = 0;
    unsigned visits = 0;
    std::array<int, 3> positions{};
    std::array<bool, 84> allowed{};

    void step() {
        layers.emplace_back();
        if (std::clock() >= deadline) throw Cap{};
        const auto& event = events[index];
        keep = index + 1 < static_cast<int>(events.size()) ? event.active & events[index + 1].active : 0;
        allowed.fill(false);
        for (int q : event.ranks) allowed[q + 1] = true;
        const auto& before = layers[index];
        auto& next = layers[index + 1];
        next.reserve(before.size());
        int enter = event.active;
        if (index) enter &= ~events[index - 1].active;
        for (parent = 0; parent < static_cast<int>(before.size()); ++parent) {
            int code = before[parent].state;
            for (int j = 0; j < labels; ++j) {
                positions[j] = code % (cards + 1);
                code /= cards + 1;
            }
            complete(enter);
        }
    }

    void complete(int enter) {
        if (!enter) {
            advance();
            return;
        }
        int j = __builtin_ctz(static_cast<unsigned>(enter));
        for (int pos = 1; pos <= cards; ++pos) {
            if (pos == positions[0] || pos == positions[1] || pos == positions[2]) continue;
            positions[j] = pos;
            complete(enter ^ (1 << j));
            positions[j] = 0;
        }
    }

    void advance() {
        if ((++visits & 1023U) == 0 && std::clock() >= deadline) throw Cap{};
        const auto& event = events[index];
        if (event.label >= 0) {
            int pos = positions[event.label];
            if (allowed[pos]) insert(pos - 1);
            return;
        }
        for (int q : event.ranks) {
            int pos = q + 1;
            if (pos != positions[0] && pos != positions[1] && pos != positions[2]) insert(q);
        }
    }

    void insert(int q) {
        int state = 0;
        for (int j = 0; j < labels; ++j) {
            if (keep & (1 << j)) state += strides[j] * moved[q][positions[j]];
        }
        if (seen[state] == index) return;
        seen[state] = index;
        int before = 0;
        for (int j = 0; j < labels; ++j) before += strides[j] * positions[j];
        layers[index + 1].push_back({state, parent, before, q});
    }

    void write(char result) const {
        std::cout << result << ' ' << index << ' ' << layers.size() - 1;
        for (size_t t = 1; t < layers.size(); ++t) {
            uint64_t hash = 0;
            for (const Trace& trace : layers[t]) hash += mix(trace.state);
            std::cout << ' ' << layers[t].size() << ' ' << hash;
        }
        if (result == 'Y') {
            std::vector<Trace> path(events.size());
            int p = 0;
            for (size_t t = events.size(); t > 0; --t) {
                path[t - 1] = layers[t][p];
                p = path[t - 1].previous;
            }
            for (const Trace& trace : path) std::cout << ' ' << trace.rank << ' ' << trace.before;
        }
        std::cout << '\n';
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    int cases, batch_ms, case_ms;
    if (!(std::cin >> cases >> batch_ms >> case_ms)) return 1;
    std::clock_t batch_limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * batch_ms / 1000;
    for (int id = 0; id < cases; ++id) {
        int cards, labels, length;
        std::cin >> cards >> labels >> length;
        if (cards < 3 || cards > 83 || labels < 1 || labels > 3 || length < 1) return 2;
        std::vector<Event> events(length);
        for (auto& event : events) {
            int count;
            std::cin >> event.active >> event.label >> count;
            event.ranks.resize(count);
            for (int& q : event.ranks) std::cin >> q;
        }
        std::clock_t limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * case_ms / 1000;
        Reachability search(cards, labels, events, limit < batch_limit ? limit : batch_limit);
        search.run();
    }
    return !std::cin;
}
