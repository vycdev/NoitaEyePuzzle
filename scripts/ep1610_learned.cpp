// Count learned clause literal participation in the existing CaDiCaL worker.
#include <cstdint>
#include <cstdlib>
#include <vector>

namespace CaDiCaL300 {
class Learner {
public:
    virtual ~Learner() = default;
    virtual bool learning(int size) = 0;
    virtual void learn(int literal) = 0;
};
}

struct Participation : CaDiCaL300::Learner {
    explicit Participation(unsigned variables) : hits(variables + 1, 0) {}

    std::vector<std::uint64_t> hits;
    std::uint64_t clauses = 0;
    std::uint64_t literals = 0;

    bool learning(int size) override {
        ++clauses;
        literals += size;
        return true;
    }

    void learn(int literal) override {
        const auto variable = static_cast<unsigned>(std::abs(literal));
        if (variable && variable < hits.size()) ++hits[variable];
    }
};

extern "C" {
Participation* ep1610_new(unsigned variables) { return new Participation(variables); }
void ep1610_delete(Participation* value) { delete value; }
const std::uint64_t* ep1610_hits(Participation* value) { return value->hits.data(); }
std::uint64_t ep1610_clauses(Participation* value) { return value->clauses; }
std::uint64_t ep1610_literals(Participation* value) { return value->literals; }
}
