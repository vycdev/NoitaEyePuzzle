 // Run only against revealed practice keys. These constraints never enter the
 // ordinary search. Check every native decision on the path to the planted key.
 void r2_probe() {
  if (!tracker) throw runtime_error("R2 plant probe needs the revealed key");
  vector<int> planted;
  for (int x = 0; x <= a; ++x)
   for (int r = 0; r < n; ++r) planted.push_back(truthvals[ix(x,r)]);
  Key k;
  k.q.assign(planted.begin() + a*n, planted.end());
  for (int x = 0; x < a; ++x) {
   vector<int> row;
   for (int r = 0; r < n; ++r) row.push_back((planted[x*n+r] + n-1)%n);
   k.t.push_back(std::move(row));
  }
  auto e = evaluate(k,true);
  if (direct(e.text,k) != fullcipher || e.known + r2.unknown != e.valid)
   throw runtime_error("R2 probe key does not replay the packet");
  const double exact = old_unknown(e.text);
  auto sample = [&](char kind, int index, const Partial& p) {
   if (!truthcompatible() || p.bad) throw runtime_error("R2 probe lost the compatible key");
   double bound = r2.upper(*this, p.text)[0];
   if (bound < exact || (kind == 'P' && bound < r2.floor))
    throw runtime_error("R2 bound rejected the revealed path or undercut its score");
   r2.log << kind << '\t' << index << '\t' << p.decided << '\t' << bound << '\t' << exact << '\n';
  };
  vector<vector<Mask>> path;
  for (int depth = 0;; ++depth) {
   if (elapsed() >= cap) throw Stop();
   path.push_back(d);
   auto p = partial();
   sample('P', depth, p);
   int bv = prefix_choice();
   if (bv < 0) bv = p.need;
   if (bv < 0) break;
   int bp = bv/(2*n), br = bv%n;
   bool inverse = bv%(2*n) >= n;
   Mask choices = d[bv];
   int y = bit(choices), baseline = inverse ? (br+n-1)%n : (br+1)%n;
   if (bp<a && support<n && (choices & (Mask(1)<<baseline))) y = baseline;
   Mask yes = Mask(1)<<y;
   if (!reduce(bv, truthvals[bv] == y ? yes : full&~yes) || !propagate())
    throw runtime_error("native R2 planted decision unexpectedly inconsistent");
   trail.clear();
  }

  // Select a random path base and add random true cells drawn from its
  // remaining undecided row/name domains. Require 250 distinct propagated states.
  mt19937 sample_rng(seed + 1447000);
  set<vector<Mask>> distinct;
  for (int attempt = 0; distinct.size() < 250 && attempt < 2500; ++attempt) {
   if (elapsed() >= cap) throw Stop();
   d = path[sample_rng()%path.size()];
   trail.clear();
   vector<int> cells;
   for (int x = 0; x <= a; ++x)
    for (int r = 0; r < n; ++r) if (pc(d[ix(x,r)]) > 1) cells.push_back(ix(x,r));
   std::shuffle(cells.begin(), cells.end(), sample_rng);
   int count = std::min(int(cells.size()), 1 + int(sample_rng()%24));
   for (int i = 0; i < count; ++i)
    if (!reduce(cells[i], Mask(1)<<truthvals[cells[i]]))
     throw runtime_error("random true cell is inconsistent");
   if (!propagate()) throw runtime_error("random truth-compatible state is inconsistent");
   if (distinct.insert(d).second) sample('S', int(distinct.size()) - 1, partial());
  }
  if (distinct.size() != 250) throw runtime_error("insufficient distinct R2 sampled states");
  status = "PROBED";
 }
