// Reverse existence search with literal physical decks and no position formula
// for the state update. A wildcard may emit any token never bound to a name.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>

struct Event {
    int name;
    std::vector<int> choices;
};

struct Cap {};

class Reverse {
public:
    Reverse(int n, int k, const std::vector<Event>& events, std::clock_t limit)
        : deck(n), tokens_for_name(k, -1), names_for_token(n, -1), wildcards(n),
          events(events), limit(limit), witness(events.size()) {
        std::iota(deck.begin(), deck.end(), 0);
    }

    void run() {
        char result = 'C';
        try {
            if (std::clock() >= limit) throw Cap{};
            result = search(static_cast<int>(events.size()) - 1) ? 'Y' : 'N';
        } catch (const Cap&) {
        }
        std::cout << result << ' ' << nodes << ' ' << deepest << " 0";
        if (result == 'Y') for (int q : witness) std::cout << ' ' << q;
        std::cout << '\n';
    }

private:
    std::vector<int> deck, tokens_for_name, names_for_token, wildcards;
    const std::vector<Event>& events;
    std::clock_t limit;
    std::vector<int> witness;
    uint64_t nodes = 0;
    int deepest = 0, wildcard_tokens = 0;

    bool matches(int name, int token) const {
        if (name < 0) return names_for_token[token] < 0;
        int expected = tokens_for_name[name];
        if (expected >= 0) return token == expected;
        return names_for_token[token] < 0 && !wildcards[token];
    }

    bool search(int t) {
        if ((++nodes & 1023U) == 0 && std::clock() >= limit) throw Cap{};
        deepest = std::max(deepest, static_cast<int>(events.size()) - 1 - t);
        if (t < 0) return wildcard_tokens + static_cast<int>(tokens_for_name.size()) <= static_cast<int>(deck.size());
        int name = events[t].name;
        int token = deck[1];
        if (!matches(name, token)) return false;
        bool fresh = name >= 0 && tokens_for_name[name] < 0;
        if (name < 0 && wildcards[token]++ == 0) ++wildcard_tokens;
        if (fresh) {
            names_for_token[token] = name;
            tokens_for_name[name] = token;
        }
        for (int q : events[t].choices) {
            if (t > 0) {
                int next_name = events[t - 1].name;
                // The card at slot 1 after the inverse is deck[q] for q>0.
                // When q=0, only the inverse rotation changes slot 1.
                int at_one = deck[q ? q : 2 % deck.size()];
                if (!matches(next_name, at_one)) continue;
            }
            std::rotate(deck.begin(), deck.begin() + 1, deck.end());
            std::reverse(deck.begin(), deck.begin() + q + 1);
            if (search(t - 1)) {
                witness[t] = q;
                return true;
            }
            std::reverse(deck.begin(), deck.begin() + q + 1);
            std::rotate(deck.begin(), deck.end() - 1, deck.end());
        }
        if (name < 0 && --wildcards[token] == 0) --wildcard_tokens;
        if (fresh) {
            names_for_token[token] = -1;
            tokens_for_name[name] = -1;
        }
        return false;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    int jobs, batch_ms, case_ms;
    if (!(std::cin >> jobs >> batch_ms >> case_ms)) return 1;
    auto batch_limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * batch_ms / 1000;
    while (jobs--) {
        int n, k, length;
        std::cin >> n >> k >> length;
        if (n < 2 || n > 83 || k > n || k > 17 || k < 1 || length < 1) return 2;
        std::vector<Event> events(length);
        for (auto& event : events) {
            int mask, count;
            std::cin >> mask >> event.name >> count;
            if (mask != (1 << k) - 1 || event.name < -1 || event.name >= k) return 3;
            event.choices.resize(count);
            for (int& q : event.choices) std::cin >> q;
        }
        auto limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * case_ms / 1000;
        Reverse(n, k, events, std::min(limit, batch_limit)).run();
    }
    return !std::cin;
}
