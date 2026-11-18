// Included inside a task-local copy of the original or wider beam's Solver.
Mask open_letters = 0;
string bridge_bank;
static constexpr size_t open_children = 256;
uint64_t open_row_branches = 0, open_row_fills = 0, open_replay_rejects = 0;
uint64_t open_cell_splits = 0;

struct SparseRow {
 Mask moved = 0;
 array<uint16_t, 4> cells{};
 bool in_bridge = false;
};
vector<vector<SparseRow>> sparse_rows;
vector<vector<vector<unsigned>>> rows_moving_site;

bool row_is_open(int p) const {
 return p < a && (open_letters & (Mask(1) << p));
}

void index_rows() {
 if (!open_letters || n > 29 || (open_letters >> a) || (open_letters & 1) ||
     pc(open_letters) > 2) throw runtime_error("bad open-letter list");
 ifstream bank(bridge_bank);
 int cards, letters;
 bank >> cards >> letters;
 if (!bank || cards != n || letters != a) throw runtime_error("bad Bridge bank header");
 sparse_rows.resize(a);
 rows_moving_site.resize(a);
 for (int p = 0; p < a; ++p) {
  int count;
  bank >> count;
  if (!bank || count <= 0) throw runtime_error("bad Bridge row count");
  set<vector<int>> baseline;
  for (int i = 0; i < count; ++i) {
   vector<int> row(n);
   for (int& value : row) bank >> value;
   if (!bank) throw runtime_error("truncated Bridge bank");
   if (row_is_open(p)) baseline.insert(std::move(row));
  }
  auto& rows = sparse_rows[p];
  auto& by_site = rows_moving_site[p];
  rows.reserve(catalogue[p].size());
  by_site.resize(n);
  int found = 0;
  for (const auto& row : catalogue[p]) {
   SparseRow sparse;
   sparse.in_bridge = row_is_open(p) && baseline.count(row);
   found += sparse.in_bridge;
   int index = 0;
   for (int r = 0; r < n; ++r) {
    if (row[r] == r) continue;
    if (index >= int(sparse.cells.size())) throw runtime_error("non-L1249 row");
    sparse.moved |= Mask(1) << r;
    sparse.cells[index++] = uint16_t(r * 32 + ((row[r] + 1) % n));
    by_site[r].push_back(unsigned(rows.size()));
   }
   rows.push_back(sparse);
  }
  if (row_is_open(p) && found != count) throw runtime_error("open domain dropped a Bridge row");
 }
}

template<class Match>
void for_each_supported_row(int p, Match accept) {
 array<Mask, 29> allowed;
 Mask required = 0;
 const auto& by_site = rows_moving_site[p];
 const vector<unsigned>* shortlist = nullptr;
 for (int r = 0; r < n; ++r) {
  allowed[r] = d[ix(p, r)];
  if (allowed[r] & (Mask(1) << ((r + 1) % n))) continue;
  required |= Mask(1) << r;
  if (!shortlist || by_site[r].size() < shortlist->size()) shortlist = &by_site[r];
 }
 const auto& rows = sparse_rows[p];
 auto compatible = [&](unsigned index) {
  const auto& row = rows[index];
  if (required & ~row.moved) return;
  for (int i = 0, k = pc(row.moved); i < k; ++i) {
   unsigned cell = row.cells[i];
   if (!(allowed[cell / 32] & (Mask(1) << (cell % 32)))) return;
  }
  accept(index, row);
 };
 if (shortlist) {
  for (unsigned index : *shortlist) compatible(index);
 } else {
  for (unsigned index = 0; index < rows.size(); ++index) compatible(index);
 }
}

bool sparse_filter(int p) {
 array<Mask, 29> supported{};
 Mask always_moved = full;
 bool found = false;
 for_each_supported_row(p, [&](unsigned, const SparseRow& row) {
  found = true;
  always_moved &= row.moved;
  for (int i = 0, k = pc(row.moved); i < k; ++i) {
   unsigned cell = row.cells[i];
   supported[cell / 32] |= Mask(1) << (cell % 32);
  }
 });
 if (!found) return false;
 for (int r = 0; r < n; ++r) {
  if (!(always_moved & (Mask(1) << r))) supported[r] |= Mask(1) << ((r + 1) % n);
  if (!reduce(ix(p, r), supported[r])) return false;
 }
 return true;
}

// The exact replay is available once the reset names and all noncandidate
// prefix moves are fixed. With a second unfinished open row, joint propagation
// is used and the full replay is available when closing the last such row.
bool prefix_replay_ready(int p) {
 for (int x = 0; x <= a; ++x) {
  if (x == p || (x < a && !freq[x])) continue;
  for (int r = 0; r < n; ++r) if (pc(d[ix(x, r)]) != 1) return false;
 }
 return true;
}

bool replays_crib(int p, unsigned index) {
 array<int, 29> initial{};
 for (int r = 0; r < n; ++r) initial[r] = bit(d[ix(a, r)]);
 vector<array<int, 29>> moves(a);
 for (int x = 0; x < a; ++x) {
  if (!freq[x]) continue;
  for (int r = 0; r < n; ++r) {
   moves[x][r] = x == p ? (catalogue[p][index][r] + 1) % n : bit(d[ix(x, r)]);
  }
 }
 for (size_t b = 0; b < knowntext.size(); ++b) {
  const auto& text = knowntext[b];
  auto end = find(text.begin(), text.end(), -1);
  auto deck = initial;
  array<int, 29> next;
  for (auto it = text.begin(); it != end; ++it) {
   int x = *it;
   if (deck[readers[x]] != fullcipher[b][it - text.begin()]) return false;
   if (it + 1 == end) break;
   for (int r = 0; r < n; ++r) next[r] = deck[moves[x][r]];
   copy_n(next.begin(), n, deck.begin());
  }
 }
 return true;
}

int next_open_crib_cell() {
 for (int p = 1; p < a; ++p) {
  if (!row_is_open(p) || !freq[p]) continue;
  int best = -1, options = n + 1;
  for (int r = 0; r < n; ++r) {
   int v = ix(p, r), count = pc(d[v]);
   if (count > 1 && count < options) {
    best = v;
    options = count;
   }
  }
  if (best >= 0) return best;
 }
 return -1;
}

template<class Enqueue>
bool branch_open(int p, Enqueue enqueue, int depth, uint64_t parent) {
 if (!row_is_open(p)) return false;
 vector<unsigned> supported;
 bool ready = prefix_replay_ready(p);
 for_each_supported_row(p, [&](unsigned index, const SparseRow&) {
  if (ready && !replays_crib(p, index)) {
   ++open_replay_rejects;
   return;
  }
  supported.push_back(index);
 });
 if (supported.size() > open_children) {
  ++open_cell_splits;
  return false; // Binary split partitions all rows, including every Bridge row.
 }
 ++open_row_branches;
 stable_partition(supported.begin(), supported.end(),
                  [&](unsigned index) { return sparse_rows[p][index].in_bridge; });
 const size_t mark = trail.size();
 for (unsigned index : supported) {
  if (elapsed() >= cap) throw Stop();
  bool ok = true;
  for (int r = 0; r < n && ok; ++r) ok = assign(p, r, (catalogue[p][index][r] + 1) % n);
  if (ok && propagate()) {
   ++open_row_fills;
   enqueue(depth + 1, parent);
  } else {
   ++fails;
  }
  undo(mark);
 }
 return true;
}

void open_stats(ostream& out) const {
 out << "\"open_row_branches\":" << open_row_branches
     << ",\"open_row_fills\":" << open_row_fills
     << ",\"open_replay_rejects\":" << open_replay_rejects
     << ",\"open_cell_splits\":" << open_cell_splits << ',';
}
