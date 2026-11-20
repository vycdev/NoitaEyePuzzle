#include "internal.hpp"
#include "so1519_native.hpp"
#include "testing.hpp"

namespace CaDiCaL300 {

thread_local HiddenOrder hidden_order;

int ordered_hidden_decision(Internal &solver, int stock) {
  auto &order = hidden_order;
  if (order.owner != &solver || order.groups.empty() || !solver.active(stock))
    return stock;

  const auto original = std::abs(solver.externalize(stock));
  if (static_cast<size_t>(original) >= order.rank.size())
    return stock;
  const int stock_rank = order.rank[original];
  if (stock_rank < 0)
    return stock;

  ++order.encountered;
  const bool use_scores = solver.use_scores();
  const auto &mapped = solver.external->e2i;
  for (int rank = 0; rank < stock_rank; ++rank) {
    // A true emission resolves this position, including when some of the
    // other emission variables have been removed by simplification.
    int best = 0;
    for (const int external : order.groups[rank]) {
      const int lit = mapped[external];
      if (!lit)
        continue;
      const int value = solver.val(lit);
      if (value > 0) {
        best = 0;
        break;
      }
      const int var = std::abs(lit);
      if (value || !solver.active(var))
        continue;
      if (!best || (use_scores ? solver.score(var) > solver.score(best)
                               : solver.bumped(var) > solver.bumped(best)))
        best = var;
    }
    if (best) {
      if (order.changed < order.trace.size())
        order.trace[order.changed] = {stock_rank, rank, original,
                                      std::abs(solver.externalize(best))};
      ++order.changed;
      return best;
    }
  }
  return stock;
}

} // namespace CaDiCaL300

using namespace CaDiCaL300;

extern "C" void so1519_install(Solver *solver, const int *ends,
                               const int *literals, int groups) {
  auto &order = hidden_order;
  order = HiddenOrder{};
  if (!groups)
    return;
  order.owner = Testing(solver).internal();
  order.rank.assign(static_cast<size_t>(solver->vars()) + 1, -1);
  for (int rank = 0; rank < groups; ++rank) {
    order.groups.emplace_back(literals + ends[rank], literals + ends[rank+1]);
    for (const auto lit : order.groups.back())
      order.rank.at(lit) = rank;
  }
}

extern "C" uint64_t so1519_count(int changed) {
  return changed ? hidden_order.changed : hidden_order.encountered;
}

extern "C" int so1519_trace(int index, int field) {
  return hidden_order.trace.at(index).at(field);
}
