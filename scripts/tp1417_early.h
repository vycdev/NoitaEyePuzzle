// Exact class filtering with conservative card-site domains for synthetic copy ties.
#pragma once

struct EarlyTies {
 struct Observation { int state, reader, card; };
 struct Segment { int start, last; };
 vector<vector<int>> anchor;
 vector<Segment> segments;
 Mask reader_sites = 0;
 uint64_t checks = 0, narrowed = 0, singletons = 0, empty = 0, forward_checks = 0;

 void load(const CopyClasses& copies, const vector<vector<int>>& crib,
           const vector<vector<int>>& cipher, const vector<int>& readers,
           const vector<Observation>& observations, const vector<Link>& links, int states) {
  if (copies.at.empty()) return;
  for (int site : readers) reader_sites |= Mask(1) << site;
  const int a = readers.size();
  vector<int> prefix_end;
  for (const auto& body : crib) {
   anchor.emplace_back(body.size(), -1);
   prefix_end.push_back(find(body.begin(), body.end(), -1) - body.begin());
  }
  // Reconstruct and verify the packet writer's shared prefixes and later known runs.
  map<pair<int, int>, int> prefix;
  size_t oi = 0, li = 0;
  int next = 1;
  auto observe = [&](size_t b, int t, int state) {
   const auto& row = observations.at(oi++);
   if (row.state != state || row.reader != readers[crib[b][t]] || row.card != cipher[b][t])
    throw runtime_error("copy anchor disagrees with crib observation");
   anchor[b][t] = state;
  };
  auto link = [&](int from, int letter, int to) {
   const auto& row = links.at(li++);
   if (row.b != a + from || row.f != letter || row.c != a + to)
    throw runtime_error("copy anchor disagrees with trajectory edge");
  };
  for (size_t b = 0; b < crib.size(); ++b) {
   int state = 0;
   for (int t = 0; t < prefix_end[b]; ++t) {
    observe(b, t, state);
    if (t + 1 == prefix_end[b]) break;
    auto [where, inserted] = prefix.emplace(make_pair(state, crib[b][t]), next);
    if (inserted) link(state, crib[b][t], next++);
    state = where->second;
   }
  }
  for (size_t b = 0; b < crib.size(); ++b) {
   int previous = -1;
   int last = -1;
   for (int t = prefix_end[b]; t < int(crib[b].size()); ++t) {
    if (crib[b][t] < 0) {
     previous = -1;
     if (copies.at[b][t] >= 0) last = t;
     continue;
    }
    observe(b, t, next);
    if (previous >= 0) link(previous, crib[b][t-1], next);
    previous = next++;
   }
   segments.push_back({max(0, prefix_end[b] - 1), last});
  }
  if (next != states || oi != observations.size() || li != links.size())
   throw runtime_error("copy anchors do not cover the crib graph");
 }

 template<class Solver>
 bool accepts(Solver& solver, const vector<vector<int>>& decoded) {
  const auto& copies = solver.copies;
  if (copies.at.empty()) return true;
  vector<Mask> candidates(copies.count, reader_sites);
  for (size_t b = 0; b < decoded.size(); ++b) {
   for (size_t t = 0; t < decoded[b].size(); ++t) {
    int id = copies.at[b][t];
    if (id >= 0 && solver.knowntext[b][t] < 0)
     candidates[id] &= Mask(1) << solver.readers[decoded[b][t]];
   }
  }
  array<Mask, 32> any_move{};
  auto advance = [&](Mask sites, Mask letters) {
   if (sites == solver.full) return sites;
   Mask reachable = 0;
   if (letters == reader_sites) {
    for (; sites && reachable != solver.full; sites &= sites - 1) {
     int site = bit(sites);
     Mask& cache = any_move[site];
     if (!cache) {
      for (int x = 0; x < solver.a && cache != solver.full; ++x)
       cache |= solver.d[solver.ix(x, site, true)];
     }
     reachable |= cache;
    }
   } else {
    for (; letters && reachable != solver.full; letters &= letters - 1) {
     int x = ::lookup[bit(letters)];
     reachable |= domain_union(solver.d.data() + solver.ix(x, 0, true), sites, solver.full);
    }
   }
   return reachable;
  };
  vector<Mask> moves;
  bool changed;
  do {
   changed = false;
   for (size_t b = 0; b < segments.size(); ++b) {
    const auto [start, last] = segments[b];
    if (last < int(decoded[b].size())) continue;
    array<Mask, 32> pos{};
    array<int, 32> upto{};
    int state = 0;
    moves.clear();
    for (int t = start; t <= last; ++t) {
     const int known = solver.knowntext[b][t];
     if (known >= 0) {
      state = anchor[b][t];
      pos.fill(0);
      moves.clear();
      moves.push_back(Mask(1) << solver.readers[known]);
      continue;
     }
     const int g = solver.fullcipher[b][t];
     const int id = copies.at[b][t];
     if (t < int(decoded[b].size())) {
      moves.push_back(Mask(1) << solver.readers[decoded[b][t]]);
      continue;
     }
     if (!pos[g]) {
      pos[g] = solver.d[solver.ix(solver.a + state, g, true)];
      upto[g] = 0;
     }
     while (upto[g] < int(moves.size()) && pos[g] != solver.full)
      pos[g] = advance(pos[g], moves[upto[g]++]);
     upto[g] = moves.size();
     const Mask legal = pos[g] & reader_sites;
     Mask letters = legal;
     if (id >= 0) {
      ++checks;
      Mask& domain = candidates[id];
      forward_checks += pc(domain) == 1;
      letters &= domain;
      if (!letters) { ++empty; return false; }
      if (letters != domain) {
       ++narrowed;
       singletons += pc(letters) == 1;
       domain = letters;
       changed = true;
      }
     } else if (!letters) {
      // Keep early pruning specific to ties. Drop this untied read's bound.
      letters = reader_sites;
     }
     pos[g] = letters;
     moves.push_back(letters);
    }
   }
   // A later member can narrow a class already visited in this pass.
  } while (changed);
  return true;
 }

 void output(const string& path) const {
  ofstream stream(path + ".ties.json");
  stream << "{\"checks\":" << checks << ",\"narrowed\":" << narrowed
         << ",\"singletons\":" << singletons << ",\"empty\":" << empty
         << ",\"forward_checks\":" << forward_checks << "}\n";
 }
};
