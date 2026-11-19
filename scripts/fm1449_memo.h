// Dead-state proofs for the Noita practice-packet search.
#include <unordered_map>
#include <unordered_set>
#include <zlib.h>

struct DeadMemo {
 enum Form : unsigned { Exact = 1, Relabel = 2, Wrong = 4 };
 enum Mode { Off, Shadow, Live, Probe };
 struct Proof {
  shared_ptr<Proof> parent;
  array<string, 3> keys;
  unsigned shadowed = 0;
  unsigned remaining = 1;
  bool invalidated = false;
  bool truth = false;
 };
 struct Depth {
  uint64_t expanded = 0;
  array<uint64_t, 3> skipped{};
 };
 struct Cache {
  unordered_set<string> keys;
  uint64_t payload = 0;
  uint64_t storage_limit = 192ull << 20;
  uint64_t refused = 0;
  uint64_t bytes() const {
   return payload + keys.size() * (sizeof(string) + 2 * sizeof(void*))
                  + keys.bucket_count() * sizeof(void*);
  }
  bool contains(const string& key) const { return keys.count(key); }
  bool insert(const string& key) {
   if (bytes() + key.size() + 128 > storage_limit) {
    ++refused;
    return false;
   }
   if (!keys.insert(key).second) return false;
   payload += key.capacity() + 1;
   return true;
  }
 };

 Mode mode = Off;
 unsigned forms = 0;
 unsigned anchors = 0;
 bool toy_keys = false;
 size_t sample_limit = 0;
 string audit_path;
 array<Cache, 3> cache;
 array<vector<Mask>, 3> roots;
 array<uint64_t, 3> direct_hits{}, planted_hits{}, closure{};
 array<uint64_t, 3> skipped{};
 vector<Depth> by_depth;
 vector<string> sample;
 mt19937 sample_rng{14490052};
 uint64_t sample_seen = 0;
 int planted_expanded = -1;
 uint64_t evicted = 0;
 uint64_t legal_leaves = 0;
 uint64_t live_skipped = 0;
 bool relabel_is_exact = false;
 ofstream trace;

 bool enabled() const { return mode == Shadow || mode == Live; }

 template<class S> void init(const S& s, vector<int> q, unsigned observations) {
  if (mode == Off && !toy_keys && audit_path.empty()) return;
  if (s.use_dfs || s.fair || s.rowcomplete || !s.blocked.empty())
   throw runtime_error("FAILMEMO requires binary best-first and no blocked key");
  anchors = observations;
  for (int label : q) if (label >= 0) anchors |= 1u << label;
  for (const auto& message : s.fullcipher)
   for (int label : message) anchors |= 1u << label;
  relabel_is_exact = pc(s.full & ~anchors) < 2;
  if (enabled() || mode == Probe) trace.open(s.out + ".fm.tsv");
  if (sample_limit && (!enabled() || !(forms & Exact)))
   throw runtime_error("Sample capture requires exact dead-state proofs");
 }

 template<class S> vector<Mask> forward(const S& s, Form form) const {
  vector<Mask> key;
  key.reserve(s.d.size() / 2);
  for (int p = 0; p < int(s.adj.size()); ++p) {
   // Deliberately invalid control: drop all trajectory deck matrices, including Q.
   if (form == Wrong && p >= s.a) break;
   const Mask* row = s.d.data() + p*2*s.n;
   key.insert(key.end(), row, row+s.n);
  }
  if (form != Relabel || relabel_is_exact) return key;
  vector<int> free_labels;
  for (int x = 0; x < s.n; ++x) if (!(anchors & (1u << x))) free_labels.push_back(x);
  vector<int> order = free_labels;
  // Present before absent at the first deck cell distinguishing the labels.
  // Labels with identical columns may be ordered arbitrarily.
  stable_sort(order.begin(), order.end(), [&](int x, int y) {
   for (size_t i = s.a*s.n; i < key.size(); ++i) {
    bool a = key[i] & (1u << x), b = key[i] & (1u << y);
    if (a != b) return a > b;
   }
   return false;
  });
  array<Mask, 32> renamed{};
  for (size_t i = 0; i < order.size(); ++i) renamed[order[i]] = 1u << free_labels[i];
  for (size_t i = s.a*s.n; i < key.size(); ++i) {
   Mask names = key[i] & ~anchors;
   key[i] &= anchors;
   for (; names; names &= names-1) key[i] |= renamed[bit(names)];
  }
  return key;
 }

 static string pack(const vector<Mask>& values) {
  auto size = uLong(values.size()*sizeof(Mask));
  uLongf bytes = compressBound(size);
  string result(bytes, '\0');
  if (compress2(reinterpret_cast<Bytef*>(result.data()), &bytes,
                reinterpret_cast<const Bytef*>(values.data()), size, 1) != Z_OK)
   throw runtime_error("Cannot compress dead-state key");
  return string(result.data(), bytes);
 }

 static vector<Mask> unpack(const string& packed, size_t count) {
  vector<Mask> result(count);
  uLongf bytes = count*sizeof(Mask);
  if (uncompress(reinterpret_cast<Bytef*>(result.data()), &bytes,
                 reinterpret_cast<const Bytef*>(packed.data()), packed.size()) != Z_OK
      || bytes != count*sizeof(Mask))
   throw runtime_error("Bad dead-state audit entry");
  return result;
 }

 unsigned stores() const {
  unsigned result = forms;
  if (relabel_is_exact && (forms & Exact)) result &= ~Relabel;
  return result;
 }

 template<class S> void start_search(const S& s) {
  for (unsigned i = 0; i < 3; ++i)
   if (stores() & (1u << i)) roots[i] = forward(s, Form(1u << i));
 }

 template<class S> shared_ptr<Proof> issue(const S& s, const shared_ptr<Proof>& parent, bool truth) {
  if (!enabled()) return nullptr;
  auto node = make_shared<Proof>();
  node->parent = parent;
  node->truth = truth;
  if (parent) ++parent->remaining;
  for (unsigned i = 0; i < 3; ++i) {
   if (!(stores() & (1u << i))) continue;
   auto key = forward(s, Form(1u << i));
   for (size_t j = 0; j < key.size(); ++j) key[j] ^= roots[i][j];
   node->keys[i] = pack(key);
  }
  return node;
 }

 unsigned hits(const Proof& node) const {
  unsigned result = 0;
  for (unsigned i = 0; i < 3; ++i)
   if ((stores() & (1u << i)) && cache[i].contains(node.keys[i])) result |= 1u << i;
  if (relabel_is_exact && (result & Exact) && (forms & Relabel)) result |= Relabel;
  return result;
 }

 void remember(const string& key) {
  if (!sample_limit) return;
  ++sample_seen;
  if (sample.size() < sample_limit) sample.push_back(key);
  else {
   auto draw = uniform_int_distribution<uint64_t>(0, sample_seen-1)(sample_rng);
   if (draw < sample_limit) sample[draw] = key;
  }
 }

 void settle(shared_ptr<Proof> node, bool dead) {
  for (; node; node = node->parent) {
   if (!dead) node->invalidated = true;
   if (--node->remaining) return;
   dead = !node->invalidated;
   if (!dead) continue;
   if (node->truth)
    throw runtime_error("A supposedly dead subtree contains the planted key");
   for (unsigned i = 0; i < 3; ++i) {
    if (!(stores() & (1u << i))) continue;
    ++closure[i];
    if (cache[i].insert(node->keys[i]) && i == 0) remember(node->keys[i]);
   }
   if (relabel_is_exact && (forms & Exact) && (forms & Relabel)) ++closure[1];
  }
 }

 bool consider(const shared_ptr<Proof>& node, bool at_pop, int depth, uint64_t serial) {
  if (!node) return false;
  unsigned inherited = node->parent ? node->parent->shadowed : 0;
  unsigned direct = hits(*node) & ~node->shadowed & ~inherited;
  node->shadowed |= inherited | direct;
  for (unsigned i = 0; i < 3; ++i) if (direct & (1u << i)) {
   ++direct_hits[i];
   planted_hits[i] += node->truth;
  }
  if (mode == Live && node->shadowed) {
   if (node->truth && !(forms & Wrong))
    throw runtime_error("FAILMEMO rejected the planted key");
   // An invalid-control hit must not become a new proof of death.
   settle(node, !(forms & Wrong));
   ++live_skipped;
   return true;
  }
  if (at_pop) {
   if (by_depth.size() <= size_t(depth)) by_depth.resize(depth+1);
   auto& row = by_depth[depth];
   ++row.expanded;
   for (unsigned i = 0; i < 3; ++i) if (node->shadowed & (1u << i)) {
    ++skipped[i];
    ++row.skipped[i];
   }
   if (node->truth) planted_expanded = depth;
   if (mode == Shadow)
    trace << serial << '\t' << depth << '\t' << node->shadowed << '\t' << node->truth << '\n';
  }
  return false;
 }

 void write_sample(const string& path) const {
  if (!sample_limit) return;
  ofstream out(path + ".fm-sample.bin", ios::binary | ios::trunc);
  for (const auto& key : sample) {
   auto bytes = uint32_t(key.size());
   out.write(reinterpret_cast<const char*>(&bytes), sizeof(bytes));
   out.write(key.data(), key.size());
  }
  if (!out) throw runtime_error("Cannot write dead-state audit sample");
 }

 void output(const string& path) {
  if (!enabled()) return;
  ofstream out(path + ".fm.json");
  auto metrics = [&](uint64_t first, uint64_t second, uint64_t third) {
   out << '[' << first << ',' << second << ',' << third << ']';
  };
  size_t relabel_cache = relabel_is_exact && (forms & Exact) && (forms & Relabel) ? 0 : 1;
  out << "{\"forms\":" << forms << ",\"anchor_labels\":" << pc(anchors)
      << ",\"relabel_is_exact\":" << relabel_is_exact
      << ",\"planted_expanded\":" << planted_expanded << ",\"evicted\":" << evicted
      << ",\"legal_leaves\":" << legal_leaves << ",\"live_skipped\":" << live_skipped
      << ",\"sample_seen\":" << sample_seen << ",\"sample_size\":" << sample.size();
  out << ",\"hits\":"; metrics(direct_hits[0],direct_hits[1],direct_hits[2]);
  out << ",\"planted_hits\":"; metrics(planted_hits[0],planted_hits[1],planted_hits[2]);
  out << ",\"closed\":"; metrics(closure[0],closure[1],closure[2]);
  out << ",\"skipped\":"; metrics(skipped[0],skipped[1],skipped[2]);
  out << ",\"entries\":"; metrics(cache[0].keys.size(),cache[relabel_cache].keys.size(),cache[2].keys.size());
  out << ",\"cache_bytes_estimate\":"; metrics(cache[0].bytes(),cache[relabel_cache].bytes(),cache[2].bytes());
  out << ",\"refused_inserts\":"; metrics(cache[0].refused,cache[relabel_cache].refused,cache[2].refused);
  out << ",\"depths\":[";
  for (size_t i = 0; i < by_depth.size(); ++i) {
   const auto& row = by_depth[i];
   if (i) out << ',';
   out << '[' << row.expanded << ',' << row.skipped[0] << ',' << row.skipped[1] << ',' << row.skipped[2] << ']';
  }
  out << "]}\n";
  trace.flush();
 }
};
