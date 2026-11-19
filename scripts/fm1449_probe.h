 // Follow the revealed practice key only for the frozen tie audit.
 void fm_probe() {
  if (!tracker) throw runtime_error("FAILMEMO probe requires a revealed practice key");
  int tied=0, merges=0, first_informative=-1, depth=0;
  for (;; ++depth) {
   if (elapsed() >= cap) throw Stop();
   const auto here = partial();
   if (here.bad || !truthcompatible()) throw runtime_error("Planted probe lost its legal key");
   if (first_informative < 0 && here.decided) first_informative=depth;
   int bv = prefix_choice();
   if (bv < 0) bv=here.need;
   if (bv < 0) break;
   int bp=bv/(2*n), br=bv%n;
   bool inverse=(bv%(2*n))>=n;
   Mask opts=d[bv];
   int y=bit(opts), baseline=inverse?(br+n-1)%n:(br+1)%n;
   if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
   Mask yes=1u<<y;
   bool truth_yes=truthvals[bv]==y;
   array<Mask,2> arms{yes,full&~yes};
   array<bool,2> legal{};
   array<double,2> averages{};
   array<int,2> decided{};
   array<vector<Mask>,2> canonical_states;
   size_t mark=trail.size();
   for (int j=0; j<2; ++j) {
    if (reduce(bv,arms[j]) && propagate()) {
     const auto child=partial();
     if (!child.bad) {
      legal[j]=true;
      decided[j]=child.decided;
      averages[j]=child.decided ? child.sum/child.decided : -3.5;
      if (first_informative < 0) canonical_states[j]=memo.forward(*this, DeadMemo::Relabel);
     }
    }
    undo(mark);
   }
   if (!legal[truth_yes ? 0 : 1]) throw runtime_error("Planted branch rejected in tie audit");
   // Equal decided counts make the unchanged progress bonus exactly equal.
   bool tie=first_informative<0 && legal[0] && legal[1] && decided[0]==decided[1]
            && averages[0]==averages[1];
   bool merged=tie && canonical_states[0]==canonical_states[1];
   tied+=tie;
   merges+=merged;
   memo.trace << depth << '\t' << here.decided << '\t' << bp << '\t' << br << '\t'
              << legal[0] << '\t' << legal[1] << '\t' << decided[0] << '\t' << decided[1]
              << '\t' << tie << '\t' << merged << '\n';
   if (!reduce(bv,arms[truth_yes ? 0 : 1]) || !propagate())
    throw runtime_error("Cannot replay planted tie audit decision");
   trail.clear();
  }
  ofstream report(out+".fm-probe.json");
  report << "{\"anchor_labels\":" << pc(memo.anchors) << ",\"first_informative_depth\":"
         << first_informative << ",\"terminal_depth\":" << depth << ",\"tied_binary\":"
         << tied << ",\"merged\":" << merges << "}\n";
  memo.trace.flush();
  status="PROBED";
 }

 // Fully decoded toy text can leave unused row cells. Enumerate every
 // remaining bank row and emit every key for the independent comparison.
 void fm_toy_leaves(int letter, vector<int>& flat) {
  if (letter == a) {
   for (int r=0; r<n; ++r) flat.push_back(bit(d[ix(a,r)]));
   leaf(flat);
   flat.resize(a*n);
   return;
  }
  for (int j : legalrows(letter)) {
   for (int v : catalogue[letter][j]) flat.push_back((v+1)%n);
   fm_toy_leaves(letter+1, flat);
   flat.resize(letter*n);
  }
 }
