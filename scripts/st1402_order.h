// A bounded round-robin search order for the synthetic deck puzzle.
// The global frontier still owns all retained states and determines eviction.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <iterator>
#include <set>

template<class Frontier>
class SubtreeSweep {
public:
    using State = typename Frontier::value_type;
    using Iterator = typename Frontier::iterator;
    static constexpr int depth_limit = 25;
    static constexpr int side_slots = 16;
    static constexpr uint64_t warmup_nodes = 24576;
    static constexpr unsigned quantum = 256;
    static constexpr unsigned max_growth = 3;

    bool toy = false;
    bool active = false;
    uint64_t global_pops = 0;
    uint64_t side_pops = 0;
    uint64_t recruited = 0;
    uint64_t nested_pulses = 0;

    Iterator select(Frontier& frontier, uint64_t expanded) {
        if (!active && expanded < (toy ? 0 : warmup_nodes))
            return std::prev(frontier.end());
        if (!active) {
            active = true;
            for (const auto& state : frontier) {
                state->subtree = 0;
                slots[0].insert(state);
            }
        }
        if (remaining == 0 || (slot != 0 && slots[slot].empty()))
            next_turn(frontier);
        --remaining;
        if (slot == 0) {
            ++global_pops;
            return std::prev(frontier.end());
        }
        ++side_pops;
        const auto& candidates = pulse.empty() ? slots[slot] : pulse;
        return frontier.find(*candidates.rbegin());
    }

    void insert(const State& state) {
        if (!active)
            return;
        slots[state->subtree].insert(state);
        if (popping_pulse)
            pulse.insert(state);
    }

    void remove(const State& state, bool popping = false) {
        if (!active)
            return;
        slots[state->subtree].erase(state);
        const bool touched_pulse = pulse.erase(state) != 0;
        if (popping)
            popping_pulse = touched_pulse;
    }

private:
    std::array<Frontier, side_slots + 1> slots;
    std::array<unsigned, side_slots + 1> visits{};
    Frontier pulse;
    int slot = 0;
    int next_slot = 1;
    unsigned remaining = 0;
    bool global_turn = true;
    bool popping_pulse = false;

    void recruit(Frontier& frontier) {
        // Commit each vacant slot to one distinct queued early branch. New
        // children inherit their parent's slot until its queue runs dry.
        int vacancy = 1;
        for (auto it = frontier.rbegin(); it != frontier.rend(); ++it) {
            while (vacancy <= side_slots && !slots[vacancy].empty())
                ++vacancy;
            if (vacancy > side_slots)
                break;
            const auto& state = *it;
            if (state->depth > depth_limit || state->subtree != 0)
                continue;
            slots[0].erase(state);
            state->subtree = vacancy;
            slots[vacancy].insert(state);
            visits[vacancy] = 0;
            ++recruited;
        }
    }

    void next_turn(Frontier& frontier) {
        pulse.clear();
        popping_pulse = false;
        const unsigned base = toy ? 2 : quantum;
        if (global_turn) {
            recruit(frontier);
            slot = 0;
            remaining = base;
            global_turn = false;
            return;
        }
        global_turn = true;
        slot = 0;
        remaining = base;
        for (int i = 0; i < side_slots; ++i) {
            const int candidate = next_slot;
            next_slot = candidate % side_slots + 1;
            if (slots[candidate].empty())
                continue;
            slot = candidate;
            const unsigned visit = visits[slot]++;
            remaining = base << std::min(visit / 2, max_growth);
            // On every other visit, give the oldest shallow decision in this
            // slot its own finite burst. Park its continuation in the same
            // slot so ordinary best-first can still reach it on later visits.
            if (visit % 2 == 1) {
                State oldest;
                for (const auto& state : slots[slot])
                    if (state->depth <= depth_limit && (!oldest || state->serial < oldest->serial))
                        oldest = state;
                if (oldest) {
                    pulse.insert(oldest);
                    ++nested_pulses;
                }
            }
            return;
        }
    }
};
