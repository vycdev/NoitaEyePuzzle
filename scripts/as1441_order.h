// Alternate expansion order for the synthetic L1249 card puzzle.
#pragma once
#include <cstdint>
#include <iterator>
#include <random>
#include <set>

enum class AgeMode { off, age, lds, random };

template<class Frontier>
class AgeOrder {
    using State = typename Frontier::value_type;
    using Iterator = typename Frontier::iterator;

    struct InsertionOrder {
        bool operator()(const State& left, const State& right) const {
            return left->serial < right->serial;
        }
    };

    struct PassOrder {
        bool operator()(const State& left, const State& right) const {
            if (left->discrepancy != right->discrepancy)
                return left->discrepancy < right->discrepancy;
            return typename Frontier::key_compare{}(right, left);
        }
    };

    std::set<State, InsertionOrder> by_age;
    std::set<State, PassOrder> by_pass;
    std::mt19937 random_picker{1441};

public:
    explicit AgeOrder(AgeMode mode) : mode(mode) {}

    void insert(const State& state) {
        if (mode == AgeMode::age)
            by_age.insert(state);
        if (mode == AgeMode::lds)
            by_pass.insert(state);
    }

    void remove(const State& state) {
        if (mode == AgeMode::age)
            by_age.erase(state);
        if (mode == AgeMode::lds)
            by_pass.erase(state);
    }

    Iterator select(Frontier& frontier, Iterator preferred, uint64_t ordinal) {
        if (mode == AgeMode::lds) {
            // Drain each discrepancy pass before taking the next one.
            // Deferred states share the native beam and its eviction rule.
            const State& next = *by_pass.begin();
            budget = next->discrepancy;
            return frontier.find(next);
        }
        if (ordinal % 4 == 0 && mode == AgeMode::age) {
            ++side_pops;
            return frontier.find(*by_age.begin());
        }
        if (ordinal % 4 == 0 && mode == AgeMode::random) {
            ++side_pops;
            using Distance = typename Frontier::difference_type;
            const auto count = static_cast<Distance>(frontier.size());
            const auto index = std::uniform_int_distribution<Distance>(0, count - 1)(random_picker);
            if (index < count / 2)
                return std::next(frontier.begin(), index);
            return std::prev(frontier.end(), count - index);
        }
        return preferred;
    }

    const AgeMode mode;
    uint64_t side_pops = 0;
    int budget = 0;
};
