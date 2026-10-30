// Exact support of source_probability.probability for a partially decoded text.
// All terms in its finite mixture are nonnegative rational numbers. Noise
// factors 22/25 and 3/(25*(a-1)) are strictly positive. Thus zero testing is
// Boolean feasibility of deterministic equalities, never floating arithmetic.
struct Fork463 {int t; vector<Vec> children;};
Vec source_prefix, source_opens;
vector<Fork463> source_forks;
int motif_min463,motif_max463,offset1463,offset2463;
bool pruning463=true;
uint64_t support_tests463=0,support_rejections463=0;

void read_source463(istream& in){
 in>>motif_min463>>motif_max463>>offset1463>>offset2463;
 source_prefix.resize(36);for(int& x:source_prefix)in>>x;
 source_opens.assign(9,0);int k=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){
  source_opens[i]=max(source_opens[i],source_prefix[k]);
  source_opens[j]=max(source_opens[j],source_prefix[k++]);
 }
 int nf;in>>nf;source_forks.clear();
 while(nf--){Fork463 f;int nc;in>>f.t>>nc;while(nc--){int z;in>>z;Vec ch(z);for(int& x:ch)in>>x;f.children.push_back(ch);}source_forks.push_back(f);}
 if(!in||*max_element(source_opens.begin(),source_opens.end())!=5||nf!=-1)
  throw runtime_error("unsupported source geometry");
 for(auto& row:ct)if(row.size()<7)throw runtime_error("source body too short");
 if(a<3||offset1463<motif_max463||offset2463<motif_max463)
  throw runtime_error("unsupported source alphabet/overlapping motif");
}

bool column_support463(const State& st,int t,const Vec& removed){
 array<bool,9> gone{};for(int b:removed)gone[b]=true;
 array<int,9> observed;observed.fill(-1);
 for(int b=0;b<9;b++)if(!gone[b]&&t<=source_opens[b]&&t<int(st.text[b].size()))observed[b]=st.text[b][t]-'0';
 const Fork463* fork=nullptr;for(auto& f:source_forks)if(f.t==t)fork=&f;
 for(int base=0;base<a;base++){
  if(!fork){bool ok=true;for(int b=0;b<9;b++)if(observed[b]>=0&&observed[b]!=base)ok=false;if(ok)return true;continue;}
  array<int,9> parent;parent.fill(-1);
  for(int j=0;j<int(fork->children.size());j++)for(int b:fork->children[j])parent[b]=j;
  bool outside=true;for(int b=0;b<9;b++)if(parent[b]<0&&observed[b]>=0&&observed[b]!=base)outside=false;
  if(!outside)continue;
  Vec forced(fork->children.size(),-1);bool ok=true;
  for(int b=0;b<9;b++)if(parent[b]>=0&&observed[b]>=0){int& val=forced[parent[b]];if(val>=0&&val!=observed[b])ok=false;val=observed[b];}
  set<int> used;for(int val:forced)if(val>=0&&!used.insert(val).second)ok=false;
  if(ok&&fork->children.size()<=size_t(a))return true;
 }
 return false;
}

bool support463(const State& st){
 ++support_tests463;
 // Integrate all global anonymous letter names: the source is invariant under
 // any single alphabet permutation, and these are equality-only predicates.
 int z=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){
  int want=source_prefix[z++],seen=min(st.text[i].size(),st.text[j].size());
  for(int t=0;t<min(want,seen);t++)if(st.text[i][t]!=st.text[j][t])return false;
  if(seen>want&&st.text[i][want]==st.text[j][want])return false;
 }
 const vector<vector<Vec>> choices={ {},{},{{0,1,2}},{{3},{5}},{{4}},{{6},{7},{8}} };
 for(int t=0;t<6;t++){
  if(choices[t].empty()){if(!column_support463(st,t,{}))return false;continue;}
  bool possible=false;
  for(auto& child:choices[t]){
   int value=-1;bool same=true;
   for(int b:child)if(t<int(st.text[b].size())){int x=st.text[b][t]-'0';if(value>=0&&value!=x)same=false;value=x;}
   if(same&&column_support463(st,t,child)){possible=true;break;}
  }
  if(!possible)return false;
 }
 // All remaining background cells have strictly positive noise probability.
 // Sum over motif length, both starts and the surviving BE child at column6.
 for(int m=motif_min463;m<=motif_max463;m++){
  for(int s1=6;s1+m+offset1463<=int(ct[1].size());s1++)
   for(int s2=6;s2+m+offset2463<=int(ct[2].size());s2++)
    for(int child=0;child<3;child++){
     bool ok=true;
     for(int k=0;k<m&&ok;k++){
      int value=-1;
      for(auto [b,t]:{pair<int,int>{1,s1+k},{1,s1+offset1463+k},{2,s2+k},{2,s2+offset2463+k}}){
       if((b==child&&t==6)||t>=int(st.text[b].size()))continue;
       int x=st.text[b][t]-'0';if(value>=0&&value!=x){ok=false;break;}value=x;
      }
     }
     if(ok)return true;
    }
 }
 return false;
}
