// Observer for synthetic frontier searches. It records decisions and never reads keys.
#pragma once

#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iomanip>

struct FrontierTrace {
    using Clock = std::chrono::steady_clock;
    enum Part { Other, Propagation, RowSupport, Matching, Composition, Reader, Score, Count };
    static constexpr int Contradiction = -1;
    static constexpr int SuffixReject = -2;
    static constexpr int Unattempted = -3;

    struct Offer {
        int64_t serial = Unattempted;
        int decided = 0;
        double priority = 0;
        int64_t evicted = -1;
    };

    std::ofstream stream;
    std::array<int64_t, Count> nanos{};
    Clock::time_point last;
    Part part = Other;
    bool active = false;

    void open(const std::string& path) {
        stream.open(path);
        if (!stream) throw std::runtime_error("cannot open decision trace");
        stream << std::setprecision(17);
    }

    void change(Part next) {
        auto now = Clock::now();
        nanos[part] += std::chrono::duration_cast<std::chrono::nanoseconds>(now - last).count();
        part = next;
        last = now;
    }

    struct Scope {
        FrontierTrace& trace;
        Part previous;
        bool measured;
        Scope(FrontierTrace& trace, Part next)
            : trace(trace), previous(trace.part), measured(trace.active) {
            if (measured) trace.change(next);
        }
        ~Scope() {
            if (measured) trace.change(previous);
        }
    };

    void offer(const Offer& value) {
        stream << ' ' << value.serial << ' ' << value.decided
               << ' ' << value.priority << ' ' << value.evicted;
    }

    void root(const Offer& value, double seconds) {
        if (!stream.is_open()) return;
        stream << "root " << seconds;
        offer(value);
        stream << '\n';
    }

    struct Expansion {
        FrontierTrace& trace;
        uint64_t serial;
        int depth;
        int variable = -1, pivot = -1, terminal = 0;
        std::array<Offer, 2> children{};
        double seconds = 0;

        Expansion(FrontierTrace& trace, uint64_t serial, int depth, double seconds)
            : trace(trace), serial(serial), depth(depth), seconds(seconds) {
            if (!trace.stream.is_open()) return;
            trace.nanos.fill(0);
            trace.part = Other;
            trace.last = Clock::now();
            trace.active = true;
        }

        ~Expansion() {
            if (!trace.active) return;
            trace.change(Other);
            trace.active = false;
            trace.stream << "node " << serial << ' ' << depth << ' ' << seconds << ' '
                         << variable << ' ' << pivot << ' ' << terminal;
            for (const auto& child : children) trace.offer(child);
            for (auto ns : trace.nanos) trace.stream << ' ' << ns;
            trace.stream << '\n';
        }
    };
};
