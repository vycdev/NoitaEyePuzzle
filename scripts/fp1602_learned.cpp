// A read-only CaDiCaL Learner. One callback per literal, with 0 ending a clause.
#include <array>
#include <cstdint>

namespace CaDiCaL300 {
class Learner {
public:
    virtual ~Learner() = default;
    virtual bool learning(int size) = 0;
    virtual void learn(int literal) = 0;
};
}

struct Counters : CaDiCaL300::Learner {
    // Sizes 1..32, then 33..64, 65..128, 129..256, 257..512, and 513+.
    std::array<std::uint64_t, 37> histogram{};
    std::uint64_t count = 0;
    std::uint64_t literals = 0;
    std::uint64_t maximum = 0;

    bool learning(int size) override {
        if (size > 0) {
            ++count;
            literals += size;
            if (static_cast<std::uint64_t>(size) > maximum) maximum = size;
            auto bucket = size - 1;
            if (size > 32) {
                bucket = 32;
                for (auto upper = 64; upper <= 512 && size > upper; upper *= 2) ++bucket;
            }
            ++histogram[bucket];
        }
        return false;
    }

    void learn(int) override {}
};

extern "C" {
Counters* fp1602_new() { return new Counters; }
void fp1602_delete(Counters* counters) { delete counters; }
void fp1602_read(const Counters* counters, std::uint64_t* values) {
    values[0] = counters->count;
    values[1] = counters->literals;
    values[2] = counters->maximum;
    for (std::size_t i = 0; i < counters->histogram.size(); ++i)
        values[3 + i] = counters->histogram[i];
}
}
