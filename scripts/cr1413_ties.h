// Exact hidden-letter equalities and a decision-independent practice observer.
#pragma once

struct CopyClasses {
 std::vector<std::vector<int>> at;
 int count = 0;

 void load(const std::string& path, const std::vector<std::vector<int>>& known) {
  if (path.empty()) return;
  std::ifstream input(path);
  if (!(input >> count) || count < 0) throw std::runtime_error("invalid copy class count");
  if (!count) return;
  for (const auto& row : known) at.emplace_back(row.size(), -1);
  for (int id = 0; id < count; ++id) {
   int members;
   if (!(input >> members) || members < 2) throw std::runtime_error("invalid copy class size");
   int crib_letter = -1;
   bool has_hidden_member = false;
   for (int member = 0; member < members; ++member) {
    int body, time;
    if (!(input >> body >> time) || body < 0 || body >= int(at.size()) ||
        time < 0 || time >= int(at[body].size()) || at[body][time] >= 0)
     throw std::runtime_error("invalid copy position");
    at[body][time] = id;
    const int letter = known[body][time];
    if (letter < 0) has_hidden_member = true;
    else if (crib_letter < 0) crib_letter = letter;
    else if (letter != crib_letter) throw std::runtime_error("conflicting copy crib");
   }
   if (has_hidden_member && crib_letter >= 0) throw std::runtime_error("unpropagated copy crib");
  }
  std::string extra;
  if (input >> extra) throw std::runtime_error("trailing copy positions");
 }

 bool accepts(size_t body, size_t time, int letter, std::vector<int>& seen) const {
  if (at.empty()) return true;
  const int id = at[body][time];
  if (id < 0) return true;
  if (seen[id] < 0) seen[id] = letter;
  return seen[id] == letter;
 }

 bool accepts_text(const std::vector<std::vector<int>>& text) const {
  if (at.empty()) return true;
  std::vector<int> seen(count, -1);
  for (size_t body = 0; body < text.size(); ++body)
   for (size_t time = 0; time < text[body].size(); ++time)
    if (!accepts(body, time, text[body][time], seen)) return false;
  return true;
 }
};

struct CopyObserver {
 std::vector<Mask> expected;
 std::vector<double> first_by_depth;
 uint64_t expanded = 0;
 int pruned = -1;

 void load(const std::string& path, int n, size_t cells) {
  if (path.empty()) return;
  std::ifstream input(path);
  expected.resize(cells);
  for (size_t base = 0; base < cells; base += 2 * n) {
   Mask used = 0;
   for (int site = 0; site < n; ++site) {
    int value;
    if (!(input >> value) || value < 0 || value >= n || (used & (Mask(1) << value)))
     throw std::runtime_error("invalid observed practice state");
    const Mask bit = Mask(1) << value;
    expected[base + site] = bit;
    expected[base + n + value] = Mask(1) << site;
    used |= bit;
   }
  }
  std::string extra;
  if (input >> extra) throw std::runtime_error("trailing observed state");
 }

 bool compatible(const std::vector<Mask>& domains, const std::vector<Change>& trail,
                 bool parent, int depth) const {
  if (expected.empty()) return false;
  if (depth == 0) {
   for (size_t i = 0; i < domains.size(); ++i)
    if (!(domains[i] & expected[i])) return false;
   return true;
  }
  if (!parent) return false;
  for (const auto& change : trail)
   if (!(domains[change.v] & expected[change.v])) return false;
  return true;
 }

 void record(int depth, double seconds) {
  ++expanded;
  if (size_t(depth) >= first_by_depth.size()) first_by_depth.resize(depth + 1, -1);
  if (first_by_depth[depth] < 0) first_by_depth[depth] = seconds;
 }

 void output(const std::string& path) const {
  if (expected.empty()) return;
  std::ofstream stream(path + ".practice.json");
  stream.precision(17);
  stream << "{\"expanded\":" << expanded << ",\"pruned_depth\":" << pruned << ",\"first_by_depth\":[";
  for (size_t i = 0; i < first_by_depth.size(); ++i) {
   if (i) stream << ',';
   stream << first_by_depth[i];
  }
  stream << "]}\n";
 }
};
