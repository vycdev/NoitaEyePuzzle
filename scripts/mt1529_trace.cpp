#include "internal.hpp"
#include "testing.hpp"

#include <array>
#include <cstdint>
#include <vector>

namespace CaDiCaL300 {
namespace {
using Sample = std::array<int64_t, 5>;
struct Trace {
  Internal *owner = nullptr;
  std::vector<int> expected;
  std::vector<int> classification;
  std::vector<int> variables;
  std::vector<Sample> samples;
  Sample first = {-1, 0, 0, 0, 0};
  int64_t next = 1;
};

thread_local Trace trace;
}

void mt1529_assign(Internal &solver, int literal, bool decision) {
  if (trace.owner != &solver || trace.first[0] >= 0)
    return;
  const int external = solver.externalize(literal);
  const size_t variable = std::abs(external);
  if (variable < trace.expected.size() && trace.expected[variable] == -external &&
      trace.classification[variable]) {
    trace.first = {solver.stats.conflicts, external, trace.classification[variable], decision, 0};
  }
}

void mt1529_conflict(Internal &solver) {
  if (trace.owner != &solver || solver.stats.conflicts < trace.next)
    return;
  Sample sample = {solver.stats.conflicts, 0, 0, 0, 0};
  const auto &mapping = solver.external->e2i;
  for (const auto external : trace.variables) {
    const int internal = mapping[external];
    if (!internal)
      continue;
    const int actual = solver.val(internal);
    if (!actual)
      continue;
    const auto count = 2 * trace.classification[external] - 1;
    ++sample[count];
    if ((actual > 0) != (trace.expected[external] > 0))
      ++sample[count + 1];
  }
  trace.samples.push_back(sample);
  trace.next = trace.next < 100000 ? 10 * trace.next : trace.next + 100000;
}
}

extern "C" void mt1529_install(CaDiCaL300::Solver *solver, int maximum,
                                const int *expected, const int *classes, int count) {
  using namespace CaDiCaL300;
  trace = Trace{};
  trace.owner = Testing(solver).internal();
  trace.expected.resize(maximum + 1);
  trace.classification.resize(maximum + 1);
  for (int i = 0; i < count; ++i) {
    const int variable = std::abs(expected[i]);
    trace.expected.at(variable) = expected[i];
    trace.classification.at(variable) = classes[i];
    trace.variables.push_back(variable);
  }
}

extern "C" int64_t mt1529_value(int sample, int field) {
  using namespace CaDiCaL300;
  if (sample == -2)
    return trace.samples.size();
  if (sample == -1)
    return trace.first.at(field);
  return trace.samples.at(sample).at(field);
}
