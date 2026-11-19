 // Independent exhaustive checker for sampled full-size dead states. It uses
 // forward domains throughout, with separate matching and table support.
 struct Audit {
  Solver& s;
  vector<Mask> domains;
  vector<vector<vector<pair<int,Mask>>>> changes;
  vector<pair<int,Mask>> undo_log;
  vector<int> pending;
  vector<char> waiting;
  size_t head=0;
  uint64_t visited=0;
  int span;

  explicit Audit(Solver& solver) : s(solver), domains(s.d.size()/2), changes(s.a),
      waiting(s.adj.size()+s.links.size()), span(s.n) {
   for (int x=0; x<s.a; ++x)
    for (const auto& legal : s.catalogue[x]) {
     vector<pair<int,Mask>> row;
     for (int r=0; r<span; ++r)
      if (r!=legal[r]) row.emplace_back(r,1u<<((legal[r]+1)%span));
     changes[x].push_back(std::move(row));
    }
  }

  void schedule(int index) {
   if (!waiting[index]) {
    waiting[index]=1;
    pending.push_back(index);
   }
  }
  bool narrow(int i, Mask options) {
   auto& cell=domains[i];
   options &= cell;
   if (options==cell) return options!=0;
   undo_log.emplace_back(i,cell);
   cell=options;
   schedule(i/span);
   for (int link : s.adj[i/span]) schedule(int(s.adj.size())+link);
   return options!=0;
  }
  void clear() {
   for (; head<pending.size(); ++head) waiting[pending[head]]=0;
   pending.clear();
   head=0;
  }
  void restore(size_t mark) {
   clear();
   while (undo_log.size()>mark) {
    auto [i, value]=undo_log.back();
    undo_log.pop_back();
    domains[i]=value;
   }
  }

  bool row_bank(int x) {
   const size_t offset=x*span;
   Mask displaced=0;
   for (int r=0; r<span; ++r)
    if (!(domains[offset+r] & (1u<<((r+1)%span)))) displaced|=1u<<r;
   array<Mask,32> allowed{};
   Mask baseline=0;
   for (const auto& row : changes[x]) {
    Mask fixed=s.full;
    bool fits=true;
    for (const auto& [r,v] : row) {
     fixed &= ~(1u<<r);
     if (!(domains[offset+r] & v)) {fits=false; break;}
    }
    if (!fits || (fixed & displaced)) continue;
    baseline |= fixed;
    for (const auto& [r,v] : row) allowed[r] |= v;
   }
   for (int r=0; r<span; ++r) {
    if (baseline & (1u<<r)) allowed[r] |= 1u<<((r+1)%span);
    if (!narrow(offset+r,allowed[r])) return false;
   }
   return true;
  }

  bool augment(int r, const Mask* row, array<int,32>& owner, Mask& seen) {
   for (Mask bits=row[r]&~seen; bits; bits &= bits-1) {
    auto col=bit(bits);
    if (seen & (1u<<col)) continue;
    seen |= 1u<<col;
    if (owner[col]<0 || augment(owner[col],row,owner,seen)) {
     owner[col]=r;
     return true;
    }
   }
   return false;
  }

  bool permutation(int matrix) {
   const int offset=matrix*span;
   const Mask* row=domains.data()+offset;
   array<int,32> owner, matched;
   owner.fill(-1);
   for (int r=0; r<span; ++r) if (pc(row[r])==1) {
    int col=bit(row[r]);
    if (owner[col]>=0) return false;
    owner[col]=r;
   }
   for (int r=0; r<span; ++r) if (pc(row[r])>1) {
    Mask seen=0;
    if (!augment(r,row,owner,seen)) return false;
   }
   for (int col=0; col<span; ++col) {
    if (owner[col]<0) return false;
    matched[owner[col]]=col;
   }
   // Edge r -> c belongs to an alternating cycle exactly when the row
   // currently matched to c can reach the column currently matched to r.
   array<Mask,32> reach{};
   for (int col=0; col<span; ++col) reach[col]=row[owner[col]];
   for (int via=0; via<span; ++via)
    for (int col=0; col<span; ++col)
     if (reach[col] & (1u<<via)) reach[col] |= reach[via];
   for (int r=0; r<span; ++r) {
    Mask allowed=0;
    for (Mask bits=row[r]; bits; bits &= bits-1) {
     int col=bit(bits);
     if (reach[col] & (1u<<matched[r])) allowed|=1u<<col;
    }
    if (!narrow(offset+r,allowed)) return false;
   }
   return true;
  }

  array<Mask,32> transpose(const Mask* row) const {
   array<Mask,32> result{};
   for (int r=0; r<span; ++r)
    for (Mask cols=row[r]; cols; cols &= cols-1) result[bit(cols)] |= 1u<<r;
   return result;
  }

  bool triangle(int b, int f, int c, bool inverse) {
   const Mask* B=domains.data()+b*span;
   const Mask* F=domains.data()+f*span;
   const Mask* C=domains.data()+c*span;
   array<Mask,32> b_inv, f_inv, c_inv;
   if (inverse) {
    b_inv=transpose(B);
    f_inv=transpose(F);
    c_inv=transpose(C);
    B=b_inv.data(); F=f_inv.data(); C=c_inv.data();
   }
   array<Mask,32> br{}, fr{}, cr{};
   for (int r=0; r<span; ++r)
    for (Mask bits=F[r]; bits; bits &= bits-1) {
     int mid=bit(bits);
     Mask shared=B[mid]&C[r];
     if (shared) {
      br[mid] |= shared; fr[r] |= 1u<<mid; cr[r] |= shared;
     }
    }
   if (inverse) {
    br=transpose(br.data()); fr=transpose(fr.data()); cr=transpose(cr.data());
   }
   for (int r=0; r<span; ++r)
    if (!narrow(b*span+r,br[r]) || !narrow(f*span+r,fr[r]) || !narrow(c*span+r,cr[r]))
     return false;
   return true;
  }

  bool propagate() {
   int matrices=int(s.adj.size());
   while (head<pending.size()) {
    int id=pending[head++];
    waiting[id]=0;
    if ((head & 63)==0 && s.elapsed()>=s.cap) throw Stop();
    if (id<matrices) {
     if ((id<s.a && !row_bank(id)) || !permutation(id)) return false;
    } else {
     auto [b,f,c]=s.links[id-matrices];
     if (!triangle(b,f,c,false) || !triangle(f,b,c,true)) return false;
    }
   }
   clear();
   return true;
  }

  struct Split {int matrix=-1, row=-1, column=-1;};
  Split choose() {
   int best_freq=-1, best_size=100;
   Split spt;
   for (int x=1; x<=s.a; ++x) {
    if (x<s.a && !s.freq[x]) continue;
    int freq=x<s.a ? s.knownfreq[x] : -1;
    for (int r=0; r<span; ++r) {
     Mask candidates=domains[x*span+r];
     int count=pc(candidates);
     if (count<2 || freq<best_freq || (freq==best_freq && count>=best_size)) continue;
     best_freq=freq; best_size=count;
     int y=bit(candidates), base=(r+1)%span;
     if (x<s.a && (candidates & (1u<<base))) y=base;
     spt={x,r,y};
    }
   }
   if (spt.matrix>=0) return spt;
   for (size_t msg=0; msg<s.fullcipher.size(); ++msg) {
    vector<int> body;
    array<int,32> position{}, age{};
    auto q=transpose(domains.data()+s.a*span);
    for (int x=0; x<span; ++x) position[x]=bit(q[x]);
    for (int symbol : s.fullcipher[msg]) {
     while (age[symbol]<int(body.size())) {
      int x=body[age[symbol]++], column=position[symbol];
      Mask sources=0;
      for (int r=0; r<span; ++r)
       if (domains[x*span+r] & (1u<<column)) sources |= 1u<<r;
      if (!sources) return {-2,-1,-1};
      if (pc(sources)>1) return {x,bit(sources),column};
      position[symbol]=bit(sources);
     }
     int letter=::lookup[position[symbol]], clue=s.knowntext[msg][body.size()];
     if (letter<0 || (clue>=0 && clue!=letter)) return {-2,-1,-1};
     body.push_back(letter);
    }
   }
   return spt;
  }

  bool dead() {
   ++visited;
   if (s.elapsed() >= s.cap) throw Stop();
   if (!propagate()) return true;
   auto [matrix,row,col]=choose();
   if (matrix<0) return matrix==-2;
   // Choosing one preimage or forbidding it partitions the same complete
   // permutations as the forward-cell split.
   auto mark=undo_log.size();
   auto mask=1u<<col;
   for (auto arm : {mask, s.full&~mask}) {
    if (narrow(matrix*span+row,arm) && !dead()) return false;
    restore(mark);
   }
   return true;
  }
 };

 void fm_audit() {
  Audit check(*this);
  auto root=memo.forward(*this,DeadMemo::Exact);
  if (!tracker) throw runtime_error("FAILMEMO audit requires a revealed positive control");
  for (int p=0; p<int(adj.size()); ++p) {
   for (int r=0; r<n; ++r) check.domains[p*n+r]=1u<<truthvals[ix(p,r)];
   check.schedule(p);
  }
  for (int i=0; i<int(links.size()); ++i) check.schedule(int(adj.size())+i);
  if (check.dead()) throw runtime_error("Independent audit rejected the planted positive control");
  check.restore(0);
  ifstream samples(memo.audit_path,ios::binary);
  if (!samples) throw runtime_error("Cannot read FAILMEMO sample");
  ofstream report(out+".fm-audit.tsv");
  uint32_t length=0;
  size_t sample_count=0;
  while (samples.read(reinterpret_cast<char*>(&length),sizeof(length))) {
   if (!length || length>4*d.size()) throw runtime_error("Invalid FAILMEMO sample length");
   string packed(length,'\0');
   if (!samples.read(packed.data(),length)) throw runtime_error("Truncated FAILMEMO sample");
   check.restore(0);
   check.domains=DeadMemo::unpack(packed,d.size()/2);
   for (size_t i=0; i<root.size(); ++i) check.domains[i]^=root[i];
   check.visited=0;
   const bool rejected=check.dead();
   report << sample_count++ << '\t' << check.visited << '\t' << rejected << '\n';
   report.flush();
   if (!rejected) throw runtime_error("Independent search did not reject a sampled FAILMEMO entry");
   check.restore(0);
  }
  if (!samples.eof() || !sample_count) throw runtime_error("Missing FAILMEMO samples");
  status="AUDITED";
 }
