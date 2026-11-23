// Single-threaded CaDiCaL 3.0.0 callbacks for practice-deck row telemetry.
// These two public interfaces are in rel-3.0.0/src/cadical.hpp.
#include <mach/mach.h>
#include <time.h>
#include <cstdint>
#include <cstdlib>
#include <vector>

namespace CaDiCaL300 {
class Terminator {
public:
    virtual ~Terminator() = default;
    virtual bool terminate() = 0;
};
class Learner {
public:
    virtual ~Learner() = default;
    virtual bool learning(int size) = 0;
    virtual void learn(int lit) = 0;
};
}

class Probe final : public CaDiCaL300::Terminator, public CaDiCaL300::Learner {
public:
    Probe(const int *owners, int variable_count, int rows)
        : owner(owners, owners + variable_count), raw(rows), unforced(rows) {}

    std::vector<int> owner;
    std::vector<uint64_t> raw, unforced;
    uint64_t all_clauses = 0, all_literals = 0;
    uint64_t stop = 0, last_memory_check = 0;
    int stopped = 0;

    bool terminate() override {
        const uint64_t now = clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
        if (now >= stop)
            stopped = 1;
        if (now - last_memory_check >= 16000000) {
            last_memory_check = now;
            mach_task_basic_info_data_t info;
            mach_msg_type_number_t count = MACH_TASK_BASIC_INFO_COUNT;
            // Leave 256 MiB of headroom before the controller's 5 GiB limit.
            const uint64_t safe_rss = 19ULL << 28;
            if (task_info(mach_task_self(), MACH_TASK_BASIC_INFO,
                          reinterpret_cast<task_info_t>(&info), &count) == KERN_SUCCESS &&
                info.resident_size >= safe_rss)
                stopped = 2;
        }
        return stopped != 0;
    }

    bool learning(int) override { return true; }

    void learn(int lit) override {
        if (!lit) {
            ++all_clauses;
            return;
        }
        ++all_literals;
        const unsigned variable = std::abs(lit);
        if (variable >= owner.size() || owner[variable] == -1)
            return;
        const int row = owner[variable];
        if (row >= 0) {
            ++raw[row];
            ++unforced[row];
        } else {
            ++raw[-row - 2];
        }
    }
};

extern "C" {
Probe *hr1677_new(const int *owners, int variables, int rows) {
    return new Probe(owners, variables, rows);
}
void *hr1677_as_learner(Probe *probe) { return static_cast<CaDiCaL300::Learner *>(probe); }
void *hr1677_as_terminator(Probe *probe) { return static_cast<CaDiCaL300::Terminator *>(probe); }
void hr1677_arm(Probe *probe, double stop) {
    probe->stop = static_cast<uint64_t>(stop * 1.e9);
    probe->stopped = 0;
}
int hr1677_stop(Probe *probe) { return probe->stopped; }
uint64_t hr1677_count(Probe *probe, int row, bool unforced) {
    if (row == -1)
        return probe->all_clauses;
    if (row == -2)
        return probe->all_literals;
    return (unforced ? probe->unforced : probe->raw)[row];
}
void hr1677_delete(Probe *probe) { delete probe; }
}
