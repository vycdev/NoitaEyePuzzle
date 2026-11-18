// Search orders for the synthetic L1249 deck puzzle. The original frontier
// owns membership and eviction. These indices only choose the next retained node.
#pragma once
#include <algorithm>
#include <cstdint>
#include <iterator>
#include <map>
#include <set>
#include <stdexcept>
#include <tuple>
#include <vector>

template<class Frontier>
class CompleteSweep {
    using State = typename Frontier::value_type;
    using Iterator = typename Frontier::iterator;
    using FrozenLess = typename Frontier::key_compare;

public:
    enum class Mode { off, round_robin, discrepancy };
    static constexpr int depth_limit = 32;
    static constexpr uint64_t round_robin_warmup = 24576;
    static constexpr uint64_t discrepancy_warmup = 4096;
    static constexpr uint64_t initial_quantum = 128;

    Mode mode = Mode::off;
    bool toy = false;
    bool active = false;
    uint64_t cycles = 0;
    uint64_t turns = 0;
    uint64_t side_pops = 0;
    uint64_t shallow_roots = 0;
    uint64_t finished_shallow_turns = 0;
    uint64_t empty_shallow_turns = 0;

    Iterator select(Frontier& frontier, uint64_t expanded) {
        const uint64_t warmup = mode == Mode::round_robin ? round_robin_warmup : discrepancy_warmup;
        if (!active && !toy && expanded < warmup)
            return std::prev(frontier.end());
        if (!active) {
            active = true;
            for (const State& state : frontier) {
                if (mode == Mode::round_robin)
                    state->subtree = 0;
                insert(state);
            }
        }

        while (!remaining || !groups.count(current)) {
            if (turn_index == order.size())
                next_cycle();
            const auto [group, shallow] = order[turn_index++];
            if (!groups.count(group)) {
                empty_shallow_turns += shallow;
                continue;
            }
            current = group;
            remaining = budget;
            ++turns;
            finished_shallow_turns += shallow;
        }

        --remaining;
        ++side_pops;
        auto& group = groups.at(current);
        const State& state = group.shallow.empty() ? *group.all.rbegin() : *group.shallow.rbegin();
        auto found = frontier.find(state);
        if (found == frontier.end())
            throw std::logic_error("scheduler index contains an evicted node");
        return found;
    }

    void insert(const State& state) {
        if (!active)
            return;
        auto& group = groups[group_of(state)];
        group.all.insert(state);
        if (state->depth <= depth_limit) {
            group.shallow.insert(state);
            if (mode == Mode::round_robin)
                shallow_index.insert(state);
        }
    }

    void remove(const State& state, bool = false) {
        if (!active)
            return;
        remove_from_group(state);
        if (mode == Mode::round_robin && state->depth <= depth_limit)
            shallow_index.erase(state);
    }

private:
    // Visit early decisions before chasing deeper suffixes inside a turn.
    struct EarlyLess {
        bool operator()(const State& left, const State& right) const {
            if (left->depth != right->depth)
                return left->depth > right->depth;
            return FrozenLess{}(left, right);
        }
    };

    struct Group {
        Frontier all;
        std::set<State, EarlyLess> shallow;
    };

    std::map<int, Group> groups;
    std::set<State, EarlyLess> shallow_index;
    std::vector<std::pair<int, bool>> order;
    size_t turn_index = 0;
    int next_group = 1;
    int current = 0;
    uint64_t budget = 0;
    uint64_t remaining = 0;

    int group_of(const State& state) const {
        return mode == Mode::round_robin ? state->subtree : state->discrepancy;
    }

    void remove_from_group(const State& state) {
        auto group = groups.find(group_of(state));
        if (group == groups.end() || group->second.all.erase(state) != 1)
            throw std::logic_error("scheduler index lost a retained node");
        if (state->depth <= depth_limit)
            group->second.shallow.erase(state);
        if (group->second.all.empty())
            groups.erase(group);
    }

    void next_cycle() {
        ++cycles;
        // Saturate only at the integer limit. Timed searches never reach it.
        budget = budget ? budget + std::min(budget, UINT64_MAX - budget)
                        : toy ? 1 : initial_quantum;
        turn_index = 0;
        order.clear();
        if (mode == Mode::discrepancy) {
            // Revisit live discrepancy tiers without replaying exhausted prefixes.
            for (int count = 0; count <= depth_limit; ++count)
                order.emplace_back(count, false);
            return;
        }

        // Snapshot every currently queued shallow root. Detached roots get
        // their own turns before the deeper tails of any earlier turn.
        const int first_new_group = next_group;
        for (auto it = shallow_index.rbegin(); it != shallow_index.rend(); ++it) {
            const State& state = *it;
            remove_from_group(state);
            state->subtree = next_group++;
            auto& group = groups[state->subtree];
            group.all.insert(state);
            group.shallow.insert(state);
            order.emplace_back(state->subtree, true);
            ++shallow_roots;
        }
        for (const auto& entry : groups)
            if (entry.first < first_new_group)
                order.emplace_back(entry.first, false);
    }
};
