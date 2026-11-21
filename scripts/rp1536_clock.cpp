// A single-threaded deadline for the synthetic Noita row checks.
// CaDiCaL 3.0.0 callback interface, renamed by PySAT to CaDiCaL300:
// https://github.com/arminbiere/cadical/blob/rel-3.0.0/src/cadical.hpp
#include <time.h>

namespace CaDiCaL300 {
class Terminator {
public:
    virtual ~Terminator() = default;
    virtual bool terminate() = 0;
};
}

class RowClock final : public CaDiCaL300::Terminator {
    double deadline = 0;

public:
    void set(double at) { deadline = at; }

    bool terminate() override {
        return static_cast<double>(clock_gettime_nsec_np(CLOCK_UPTIME_RAW)) / 1e9 >= deadline;
    }
};

extern "C" {
RowClock *rp1536_new_clock() { return new RowClock(); }
void rp1536_set_clock(RowClock *clock, double deadline) { clock->set(deadline); }
void rp1536_free_clock(RowClock *clock) { delete clock; }
}
