// Exact moved-pair postings shared by all letters. The untouched value is
// implicit, with a per-site bitmap for its complement.
#pragma once

struct PackedRow {
 uint32_t code;
 static constexpr int image[6][4] = {{0,1,2,3}, {1,2,0,3}, {2,0,1,3},
                                     {1,0,3,2}, {2,3,0,1}, {3,2,1,0}};
 int site(int i) const { return (code >> (7*i)) & 127; }
 int kind() const { return code >> 28; }
 int size() const { return kind() == 0 ? 0 : kind() < 3 ? 3 : 4; }
 int operator[](int r) const {
  for(int i=0;i<size();++i) if(site(i)==r) return site(image[kind()][i]);
  return r;
 }
};

template<class Mask> struct RowIndex {
 using Word = uint64_t;
 using ClockCheck = function<void()>;
 struct Letter {
  vector<Word> live, base;
  vector<uint32_t> pair_count, moved;
  vector<Mask> domains;
  uint32_t count=0;
 };
 int n=0, words=0;
 vector<PackedRow> rows;
 vector<uint32_t> offsets, postings, pair_totals;
 vector<vector<Word>> touched;
 vector<Letter> letters;
 uint64_t posting_visits=0, rows_added=0, rows_removed=0;
 ClockCheck check;

 int advance(int t) const { return t+1==n ? 0 : t+1; }
 int pair(int r,int v) const { return r*n+v; }
 template<class Visit> void literals(PackedRow row, Visit visit) const {
  for(int j=0;j<row.size();++j)
   visit(row.site(j),advance(row.site(PackedRow::image[row.kind()][j])));
 }
 static bool has(const vector<Word>& bits,uint32_t id) {
  return bits[id/64] & (Word(1)<<(id%64));
 }
 static void set(vector<Word>& bits,uint32_t id) { bits[id/64] |= Word(1)<<(id%64); }
 static int bit(Mask m) {
  const uint64_t low=uint64_t(m);
  return low ? __builtin_ctzll(low) : 64+__builtin_ctzll(uint64_t(__uint128_t(m)>>64));
 }
 template<class Visit> static void each(Word word,size_t offset,Visit visit) {
  while(word){
   const uint32_t id=uint32_t(offset*64+__builtin_ctzll(word));
   word &= word-1;
   visit(id);
  }
 }
 void build(int cards,int a) {
  n=cards;
  const size_t triples=n<3 ? 0 : size_t(n)*(n-1)*(n-2)/6;
  const size_t quads=n<4 ? 0 : size_t(n)*(n-1)*(n-2)*(n-3)/24;
  rows.reserve(1+2*triples+3*quads);
  rows.push_back({0});
  for(int u=0;u<n;++u){
   check();
   for(int v=u+1;v<n;++v)for(int w=v+1;w<n;++w){
    const unsigned sites=u|(v<<7)|(w<<14);
    rows.push_back({sites|(1u<<28)});
    rows.push_back({sites|(2u<<28)});
    for(int z=w+1;z<n;++z){
     const unsigned four=sites|(z<<21);
     for(unsigned kind=3;kind<=5;++kind) rows.push_back({four|(kind<<28)});
    }
   }
  }
  words=int((rows.size()+63)/64);
  touched.assign(n,vector<Word>(words));
  pair_totals.assign(n*n,0);
  vector<uint32_t> moved_totals(n,0);
  for(uint32_t id=0;id<rows.size();++id){
   if((id&16383)==0) check();
   literals(rows[id],[&](int r,int v){
    ++pair_totals[pair(r,v)];
    ++moved_totals[r];
    set(touched[r],id);
   });
  }
  offsets.assign(n*n+1,0);
  partial_sum(pair_totals.begin(),pair_totals.end(),offsets.begin()+1);
  postings.resize(offsets.back());
  vector<uint32_t> cursor=offsets;
  for(uint32_t id=0;id<rows.size();++id){
   if((id&16383)==0) check();
   literals(rows[id],[&](int r,int v){ postings[cursor[pair(r,v)]++]=id; });
  }
  letters.resize(a);
  for(int x=0;x<a;++x){
   check();
   auto& letter=letters[x];
   letter.live.assign(words,~Word(0));
   if(rows.size()%64) letter.live.back()=(Word(1)<<(rows.size()%64))-1;
   letter.count=uint32_t(rows.size());
   letter.pair_count=pair_totals;
   letter.moved=moved_totals;
   letter.domains.assign(n,(Mask(1)<<n)-1);
  }
  restrict_bank(0,{0});
 }
 void count_row(Letter& letter,uint32_t id,int step) {
  letter.count+=step;
  literals(rows[id],[&](int r,int v){
   letter.pair_count[pair(r,v)]+=step;
   letter.moved[r]+=step;
  });
 }
 void restrict_bank(int x,const vector<uint32_t>& ids) {
  auto& letter=letters[x];
  fill(letter.live.begin(),letter.live.end(),0);
  fill(letter.pair_count.begin(),letter.pair_count.end(),0);
  fill(letter.moved.begin(),letter.moved.end(),0);
  letter.count=0;
  for(uint32_t id:ids){
   set(letter.live,id);
   count_row(letter,id,1);
  }
 }
 void freeze_root() {
  for(auto& letter:letters) letter.base=letter.live;
 }
 bool matches(uint32_t id,const Mask* domains,Mask forced) const {
  const PackedRow row=rows[id];
  Mask sites=0;
  for(int j=0;j<row.size();++j){
   const int r=row.site(j);
   const int v=advance(row.site(PackedRow::image[row.kind()][j]));
   if(!(domains[r]&(Mask(1)<<v))) return false;
   sites|=Mask(1)<<r;
  }
  return (forced&~sites)==0;
 }
 template<class Visit> void posting(int key,Visit visit) {
  for(uint32_t i=offsets[key];i<offsets[key+1];++i){
   if((i&16383)==0) check();
   visit(postings[i]);
  }
 }
 void sync(int x,const Mask* domains) {
  auto& letter=letters[x];
  // Forward and inverse reductions keep the forward cells authoritative.
  Mask forced=0, baseline_removed=0, baseline_restored=0;
  for(int r=0;r<n;++r){
   const Mask baseline=Mask(1)<<advance(r);
   if(!(domains[r]&baseline)){
    forced|=Mask(1)<<r;
    if(letter.domains[r]&baseline) baseline_removed|=Mask(1)<<r;
   }else if(!(letter.domains[r]&baseline)) baseline_restored|=Mask(1)<<r;
  }
  auto remove=[&](uint32_t id){
   if(!has(letter.live,id)) return;
   letter.live[id/64]&=~(Word(1)<<(id%64));
   count_row(letter,id,-1);
   ++rows_removed;
  };
  auto restore=[&](uint32_t id){
   if(has(letter.live,id)||!has(letter.base,id)||!matches(id,domains,forced)) return;
   set(letter.live,id);
   count_row(letter,id,1);
   ++rows_added;
  };
  if(baseline_removed){
   // Losing an implicit baseline can discard nearly the entire row set.
   // Intersect its complement and rebuild counts from the small retained set.
   Letter retained;
   retained.live.resize(words);
   retained.pair_count.resize(n*n);
   retained.moved.resize(n);
   for(int w=0;w<words;++w){
    if((w&2047)==0) check();
    Word keep=letter.live[w];
    for(Mask sites=baseline_removed;sites&&keep;sites&=sites-1) keep&=touched[bit(sites)][w];
    each(keep,w,[&](uint32_t id){
     if(matches(id,domains,forced)){
      set(retained.live,id);
      count_row(retained,id,1);
     }
    });
   }
   rows_removed+=letter.count-retained.count;
   letter.live.swap(retained.live);
   letter.pair_count.swap(retained.pair_count);
   letter.moved.swap(retained.moved);
   letter.count=retained.count;
  }else{
   for(int r=0;r<n;++r){
    for(Mask gone=letter.domains[r]&~domains[r];gone;gone&=gone-1){
     const int k=pair(r,bit(gone));
     if(!letter.pair_count[k]) continue;
     posting_visits+=offsets[k+1]-offsets[k];
     posting(k,remove);
    }
   }
  }
  if(baseline_restored){
   for(int w=0;w<words;++w){
    if((w&2047)==0) check();
    const Word possible=letter.base.at(w)&~letter.live[w];
    Word affected=0;
    for(Mask sites=baseline_restored;sites;sites&=sites-1) affected|=~touched[bit(sites)][w];
    each(possible&affected,w,restore);
   }
  }
  for(int r=0;r<n;++r){
   const Mask baseline=Mask(1)<<advance(r);
   for(Mask added=domains[r]&~letter.domains[r]&~baseline;added;added&=added-1){
    const int k=pair(r,bit(added));
    posting_visits+=offsets[k+1]-offsets[k];
    posting(k,restore);
   }
  }
  copy_n(domains,n,letter.domains.begin());
 }
 Mask support(int x,int r) const {
  const auto& letter=letters[x];
  Mask keep=letter.count>letter.moved[r] ? Mask(1)<<advance(r) : 0;
  for(int v=0;v<n;++v) if(letter.pair_count[pair(r,v)]) keep|=Mask(1)<<v;
  return keep;
 }
 PackedRow first(int x) const {
  const auto& letter=letters[x];
  for(size_t w=0;w<letter.live.size();++w)
   if(letter.live[w]) return rows[w*64+__builtin_ctzll(letter.live[w])];
  throw runtime_error("no canonical legal row");
 }
};
