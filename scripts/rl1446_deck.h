// Deck relations for repeated passages in the synthetic Noita puzzle.
struct DeckRelations {
 using Permutation = array<int, 32>;
 struct Window {
  int id, i, s, j, t;
  vector<pair<int, int>> arrows;
  array<int, 32> cycle_size{};
 };
 struct Check {
  int applied = 0;
  int first_window = -1;
  int rejected_window = -1;
  bool cycle_failure = false;
  bool possible() const { return rejected_window < 0; }
 };

 vector<Window> windows;
 vector<vector<int>> trie;
 uint64_t checks = 0, active_checks = 0, narrowed_cells = 0;
 uint64_t cycle_rejections = 0, name_rejections = 0, completion_checks = 0;
 int first_depth = -1, first_window = -1, first_rejection_depth = -1;

 void load(const string& path, int n, int a, const vector<vector<int>>& cipher,
           const vector<Link>& links, int states) {
  if (path.empty()) return;
  ifstream input(path);
  int count;
  if (!(input >> count) || count < 0) throw runtime_error("bad deck-relation file");
  set<int> ids;
  for (int k = 0; k < count; ++k) {
   Window w;
   int m;
   if (!(input >> w.id >> w.i >> w.s >> w.j >> w.t >> m) || w.id < 0 ||
       !ids.insert(w.id).second || w.i < 0 || w.i >= int(cipher.size()) ||
       w.j < 0 || w.j >= int(cipher.size()) || w.s < 0 || w.s >= int(cipher[w.i].size()) ||
       w.t < 0 || w.t >= int(cipher[w.j].size()) || m <= 0 || m > n)
    throw runtime_error("bad deck-relation window");
   Permutation chart;
   chart.fill(-1);
   Mask outputs = 0;
   for (int z = 0; z < m; ++z) {
    int left, right;
    if (!(input >> left >> right) || left < 0 || left >= n || right < 0 || right >= n ||
        chart[left] >= 0 || (outputs & (Mask(1) << right)))
     throw runtime_error("deck relation is not a partial bijection");
    chart[left] = right;
    outputs |= Mask(1) << right;
    w.arrows.emplace_back(left, right);
   }
   for (int g = 0; g < n; ++g) {
    int card = chart[g];
    for (int length = 1; card >= 0 && length <= n; ++length) {
     if (card == g) {
      w.cycle_size[g] = length;
      break;
     }
     card = chart[card];
    }
   }
   windows.push_back(std::move(w));
  }
  string extra;
  if (input >> extra) throw runtime_error("trailing deck-relation data");
  if (windows.empty()) return;
  trie.assign(states, vector<int>(a, -1));
  for (const auto& link : links) trie[link.b-a][link.f] = link.c-a;
 }

 static Mask image(const Permutation& perm, Mask positions) {
  Mask result = 0;
  for (; positions; positions &= positions - 1) result |= Mask(1) << perm[bit(positions)];
  return result;
 }

 // A prefix product contains reset slots, independent of the reset deck's names.
 // A frozen clue-trie state can also supply a direct inverse deck domain.
 struct Endpoint {
  Permutation product{};
  bool exact = false;
  int trie_state = -1;
 };

 template<class Solver>
 Check check(Solver& s, const vector<vector<int>>& decided, bool narrow) const {
  Check result;
  vector<map<int, Endpoint>> wanted(decided.size());
  vector<const Window*> ready;
  auto available = [&](int b) {
   const auto& clues = s.knowntext[b];
   int offset = decided[b].size();
   while (offset < int(clues.size()) && clues[offset] >= 0) ++offset;
   return offset;
  };
  vector<int> lengths;
  for (int b = 0; b < int(decided.size()); ++b) lengths.push_back(available(b));
  for (const auto& w : windows) {
   if (lengths[w.i] < w.s || lengths[w.j] < w.t) continue;
   wanted[w.i].try_emplace(w.s);
   wanted[w.j].try_emplace(w.t);
   ready.push_back(&w);
  }
  if (ready.empty()) return result;

  for (int b = 0; b < int(wanted.size()); ++b) {
   Endpoint endpoint;
   iota(endpoint.product.begin(), endpoint.product.end(), 0);
   endpoint.exact = true;
   endpoint.trie_state = 0;
   int offset = 0;
   for (auto& [target, saved] : wanted[b]) {
    for (; offset < target; ++offset) {
     int x = offset < int(decided[b].size()) ? decided[b][offset] : s.knowntext[b][offset];
     if (endpoint.trie_state >= 0) endpoint.trie_state = trie[endpoint.trie_state][x];
     if (!endpoint.exact) continue;
     const Mask* move = s.d.data() + s.ix(x, 0);
     Permutation next{};
     for (int p = 0; p < s.n; ++p) {
      if (pc(move[p]) != 1) {
       endpoint.exact = false;
       break;
      }
      next[p] = endpoint.product[bit(move[p])];
     }
     if (endpoint.exact) endpoint.product = next;
    }
    saved = endpoint;
   }
  }

  for (const auto* w : ready) {
   const Endpoint& left = wanted[w->i].at(w->s);
   const Endpoint& right = wanted[w->j].at(w->t);
   bool quotient_ready = left.exact && right.exact;
   bool trie_ready = left.trie_state >= 0 && right.trie_state >= 0;
   if (!quotient_ready && !trie_ready) continue;
   if (!result.applied++) result.first_window = w->id;

   if (quotient_ready) {
    Permutation quotient{}, inverse{};
    for (int p = 0; p < s.n; ++p) {
     quotient[left.product[p]] = right.product[p];
     inverse[right.product[p]] = left.product[p];
    }
    array<Mask, 33> slots_by_size{};
    array<int, 33> available_cycles{}, observed_glyphs{};
    for (int p = 0; p < s.n; ++p) {
     int length = 1;
     for (int k = quotient[p]; k != p; k = quotient[k]) ++length;
     slots_by_size[length] |= Mask(1) << p;
     ++available_cycles[length];
     ++observed_glyphs[w->cycle_size[p]];
    }
    for (int length = 1; length <= s.n; ++length)
     if (observed_glyphs[length] > available_cycles[length]) {
      result.rejected_window = w->id;
      result.cycle_failure = true;
      return result;
     }

    for (auto [g, h] : w->arrows) {
     int v = s.ix(s.a, g, true), u = s.ix(s.a, h, true);
     Mask src = s.d[v], dst = s.d[u];
     if (w->cycle_size[g]) src &= slots_by_size[w->cycle_size[g]];
     // A fixed arrow needs a fixed point. A nonfixed arrow needs two
     // distinct positions, even if the glyph domains still overlap.
     else src &= ~slots_by_size[1];
     src &= image(inverse, dst);
     dst &= image(quotient, src);
     if (!src || !dst || (narrow && (!s.reduce(v, src) || !s.reduce(u, dst)))) {
      result.rejected_window = w->id;
      return result;
     }
    }
   }
   if (trie_ready) {
    for (auto [g, h] : w->arrows) {
     int v = s.ix(s.a + left.trie_state, g, true);
     int u = s.ix(s.a + right.trie_state, h, true);
     Mask common = s.d[v] & s.d[u];
     if (!common || (narrow && (!s.reduce(v, common) || !s.reduce(u, common)))) {
      result.rejected_window = w->id;
      return result;
     }
    }
   }
  }
  return result;
 }

 template<class Solver>
 bool filter(Solver& s, const vector<vector<int>>& decided, int depth, bool& changed) {
  if (windows.empty()) return true;
  ++checks;
  const size_t mark = s.trail.size();
  const Check result = check(s, decided, true);
  if (result.applied) {
   ++active_checks;
   if (first_depth < 0 || depth < first_depth) {
    first_depth = depth;
    first_window = result.first_window;
   }
  }
  changed = s.trail.size() != mark;
  if (changed) narrowed_cells += s.trail.size() - mark;
  if (result.possible() && (!changed || s.propagate())) return true;
  if (result.cycle_failure) ++cycle_rejections;
  else ++name_rejections;
  if (first_rejection_depth < 0 || depth < first_rejection_depth) first_rejection_depth = depth;
  return false;
 }

 bool complete(const vector<int>& key, const vector<vector<int>>& bodies, int n, int a) {
  if (windows.empty()) return true;
  ++completion_checks;
  vector<map<int, Permutation>> decks(bodies.size());
  for (const auto& w : windows) {
   decks[w.i].try_emplace(w.s);
   decks[w.j].try_emplace(w.t);
  }
  for (int b = 0; b < int(bodies.size()); ++b) {
   Permutation deck{};
   copy_n(key.begin() + a*n, n, deck.begin());
   int offset = 0;
   for (auto& [target, saved] : decks[b]) {
    for (; offset < target; ++offset) {
     Permutation next{};
     const int* move = key.data() + bodies[b][offset]*n;
     for (int p = 0; p < n; ++p) next[p] = deck[move[p]];
     deck = next;
    }
    saved = deck;
   }
  }
  for (const auto& w : windows) {
   const auto& left = decks[w.i].at(w.s);
   const auto& right = decks[w.j].at(w.t);
   Permutation chart{};
   for (int p = 0; p < n; ++p) chart[left[p]] = right[p];
   for (auto [g, h] : w.arrows) if (chart[g] != h) return false;
  }
  return true;
 }

 void output(const string& path) const {
  if (windows.empty()) return;
  ofstream file(path + ".relations.json");
  file << "{\"checks\":" << checks << ",\"active_checks\":" << active_checks
       << ",\"narrowed_cells\":" << narrowed_cells << ",\"cycle_rejections\":" << cycle_rejections
       << ",\"name_rejections\":" << name_rejections << ",\"completion_checks\":" << completion_checks
       << ",\"minimum_applied_depth\":" << first_depth << ",\"first_window\":" << first_window
       << ",\"minimum_rejected_depth\":" << first_rejection_depth << "}\n";
 }
};
