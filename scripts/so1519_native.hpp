#ifndef SO1519_NATIVE_HPP
#define SO1519_NATIVE_HPP

#include <array>
#include <vector>

namespace CaDiCaL300 {

struct Internal;

struct HiddenOrder {
  Internal *owner = nullptr;
  std::vector<int> rank;
  std::vector<std::vector<int>> groups;
  std::array<std::array<int, 4>, 16> trace{};
  uint64_t encountered = 0;
  uint64_t changed = 0;
};

extern thread_local HiddenOrder hidden_order;
int ordered_hidden_decision(Internal &solver, int stock);

} // namespace CaDiCaL300

#endif
