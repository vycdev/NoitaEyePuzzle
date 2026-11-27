// A single-threaded CPU and awake-time limit for the practice deck solver.
#include <time.h>

namespace CaDiCaL300 {
class Terminator {
public:
    virtual ~Terminator() {}
    virtual bool terminate() = 0;
};
}

class Deadline final : public CaDiCaL300::Terminator {
public:
    Deadline(double cpu, double awake) : cpu(cpu), awake(awake) {}
    bool terminate() override {
        return clock_gettime_nsec_np(CLOCK_PROCESS_CPUTIME_ID) >= cpu * 1.e9
            || clock_gettime_nsec_np(CLOCK_UPTIME_RAW) >= awake * 1.e9;
    }

private:
    double cpu;
    double awake;
};

extern "C" Deadline *cq1882_connect(double cpu, double awake) {
    return new Deadline(cpu, awake);
}

extern "C" void cq1882_delete(Deadline *timer) {
    delete timer;
}
