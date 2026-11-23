// Native awake-time deadline for the pinned CaDiCaL 3.0.0 solve loop.
#include <time.h>

// Callback interface from the CaDiCaL 3.0.0 public header. The solver pointer
// itself stays in the existing Python wrapper.
namespace CaDiCaL300 {
class Terminator {
public:
    virtual ~Terminator() {}
    virtual bool terminate() = 0;
};
}

class AwakeDeadline final : public CaDiCaL300::Terminator {
public:
    double stop = 0;
    bool hit = false;

    bool terminate() override {
        hit = clock_gettime_nsec_np(CLOCK_UPTIME_RAW) >= stop * 1.e9;
        return hit;
    }
};

extern "C" {
AwakeDeadline *cw1656_make_deadline() { return new AwakeDeadline; }
void cw1656_set_deadline(AwakeDeadline *timer, double stop) {
    timer->stop = stop;
    timer->hit = false;
}
bool cw1656_deadline_hit(const AwakeDeadline *timer) { return timer->hit; }
void cw1656_delete_deadline(AwakeDeadline *timer) { delete timer; }
}
