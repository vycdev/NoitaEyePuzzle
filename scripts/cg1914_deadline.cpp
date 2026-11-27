// Single-threaded timeout polled by the CaDiCaL 1.9.5 puzzle solver.
#include <time.h>

namespace CaDiCaL195 {
class Terminator {
public:
    virtual ~Terminator() {}
    virtual bool terminate() = 0;
};
}

class Deadline final : public CaDiCaL195::Terminator {
public:
    double cpu = 0;
    double awake = 0;

    bool terminate() override {
        return clock_gettime_nsec_np(CLOCK_PROCESS_CPUTIME_ID) >= cpu * 1.e9
            || clock_gettime_nsec_np(CLOCK_UPTIME_RAW) >= awake * 1.e9;
    }
};

extern "C" Deadline *cg1914_new_timer() { return new Deadline; }
extern "C" void cg1914_delete_timer(Deadline *timer) { delete timer; }
extern "C" void cg1914_set_timer(Deadline *timer, double cpu, double awake) {
    timer->cpu = cpu;
    timer->awake = awake;
}
