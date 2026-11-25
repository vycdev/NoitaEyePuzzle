#include <limits>
#include <time.h>

namespace CaDiCaL300 {
class Terminator {
public:
    virtual ~Terminator() = default;
    virtual bool terminate() = 0;
};
}

static double seconds(clockid_t clock) {
    timespec now{};
    clock_gettime(clock, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

class Deadline final : public CaDiCaL300::Terminator {
public:
    double cpu = std::numeric_limits<double>::infinity();
    double wall = std::numeric_limits<double>::infinity();

    bool terminate() override {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) >= cpu ||
               seconds(CLOCK_UPTIME_RAW) >= wall;
    }
};

extern "C" {
Deadline* jp1746_new() { return new Deadline; }
void jp1746_set(Deadline* timer, double cpu_seconds, double wall) {
    timer->cpu = seconds(CLOCK_PROCESS_CPUTIME_ID) + cpu_seconds;
    timer->wall = wall;
}
void jp1746_delete(Deadline* timer) { delete timer; }
}
