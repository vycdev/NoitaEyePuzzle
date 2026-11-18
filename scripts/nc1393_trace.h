// Observations for the exposed synthetic card-puzzle replays.
#pragma once

#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <exception>
#include <iomanip>
#include <set>
#include <stdexcept>
#include <utility>

struct NCTrace {
    enum Kind { Other, Row, Perm, Composition, Propagate, Partial, Frontier, Certificate, Log, Count };
    using Clock = std::chrono::steady_clock;
    using Sample = std::array<double, Count>;

    std::ofstream log;
    Sample times{};
    Clock::time_point tick;
    Kind kind = Other;
    bool measuring = false;
    int oracle = 0;
    int arm = -1;
    uint64_t parent = UINT64_MAX;
    uint64_t truth_live = 0;
    std::set<uint64_t> row_compatible;
    bool current_rows = true;

    void account(Clock::time_point now) {
        times[kind] += std::chrono::duration<double>(now - tick).count();
        tick = now;
    }

    struct Scope {
        NCTrace& trace;
        Kind previous;

        Scope(NCTrace& trace, Kind current) : trace(trace), previous(trace.kind) {
            if (trace.measuring) {
                trace.account(Clock::now());
                trace.kind = current;
            }
        }

        ~Scope() {
            if (trace.measuring) {
                trace.account(Clock::now());
                trace.kind = previous;
            }
        }
    };

    void open(const std::string& out) {
        log.open(out + ".nc.tsv");
        if (!log) throw std::runtime_error("cannot write puzzle trace");
        log << std::setprecision(17);
        measuring = true;
        tick = Clock::now();
    }

    void finish() {
        account(Clock::now());
        log << "t";
        for (double time : times) log << '\t' << time;
        log << '\n';
    }

    void queued(uint64_t serial, int depth, bool truth, bool rows, int decided, double priority) {
        Scope scope(*this, Log);
        log << "e\t" << serial << '\t' << parent << '\t' << arm << '\t' << depth << '\t'
            << truth << '\t' << decided << '\t' << priority << '\t' << rows << '\n';
        truth_live += truth;
        if (rows) row_compatible.insert(serial);
    }

    void discarded(uint64_t serial, bool truth, double seconds) {
        Scope scope(*this, Log);
        log << "p\t" << serial << '\t' << truth << '\t' << seconds << '\n';
        truth_live -= truth;
        row_compatible.erase(serial);
    }

    void decision(uint64_t node, int variable, int yes_value, int truth_value) {
        Scope scope(*this, Log);
        log << "d\t" << node << '\t' << variable << '\t' << yes_value << '\t' << truth_value << '\n';
    }

    void certificate(uint64_t node) {
        Scope scope(*this, Log);
        log << "c\t" << node << '\n';
    }

    struct Node {
        NCTrace& trace;
        uint64_t number;
        uint64_t serial;
        uint64_t pending;
        size_t frontier;
        int depth;
        bool truth;
        double start;

        Node(NCTrace& trace, uint64_t number, uint64_t serial, size_t frontier, int depth,
             bool truth, double start)
            : trace(trace), number(number), serial(serial), pending(trace.truth_live), frontier(frontier),
              depth(depth), truth(truth), start(start) {
            trace.truth_live -= truth;
            trace.current_rows = trace.row_compatible.erase(serial) != 0;
            trace.parent = serial;
            trace.arm = -1;
            Scope scope(trace, Log);
            trace.log << "s\t" << number << '\t' << serial << '\t' << start << '\n';
        }

        ~Node() {
            Scope scope(trace, Log);
            trace.log << "n\t" << number << '\t' << serial << '\t' << depth << '\t' << truth
                      << '\t' << pending << '\t' << frontier << '\t' << start;
            trace.log << '\t' << (std::uncaught_exceptions() != 0);
            trace.log << '\n';
        }
    };
};
