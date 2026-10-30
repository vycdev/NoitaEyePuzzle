// Step555 P1: effective-action enumeration, common-factor compatibility,
// and paired-state forced reader-site entries. One serial exhaustive worker.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock; using Perm=array<uint8_t,12>;
using Bits=vector<uint64_t>;
struct Recipe { Perm t{}; vector<int> pairs; };
struct Relative { Perm v{}; Bits support; };
struct State { array<Perm,9>d{};array<int,9>at{};array<vector<int>,9>text; };
struct Geometry { int s1,s2,child; };
int n,a,m,f,mm,off1,off2;array<vector<int>,9>ct;
array<array<int,9>,9>prefix{};
vector<Recipe>D;vector<Relative>rels;vector<int>readers;
vector<Geometry>geometries;
Perm U0;array<Perm,6>U{};array<int,6>chosen{};
Clock::time_point begin_time;double cap;bool timedout=false;
uint64_t nodes=0,permutations=0,endpoint_tests=0,paired_tests=0,forced_rejections=0;
uint64_t action_candidates=0,leaves=0;
set<string>catalogue;ofstream output;
double elapsed(){return chrono::duration<double>(Clock::now()-begin_time).count();}
bool expired(){ if(elapsed()>=cap)timedout=true;return timedout; }
string code(const Perm&v){return string(reinterpret_cast<const char*>(v.data()),n);}
string join(const vector<int>&v){string s;for(int x:v){if(!s.empty())s+=',';s+=to_string(x);}return s;}
vector<int> asvec(const Perm&v){return vector<int>(v.begin(),v.begin()+n);}
Bits intersect(const Bits&x,const Bits&y){Bits z(x.size());for(size_t i=0;i<x.size();i++)z[i]=x[i]&y[i];return z;}
bool nonempty(const Bits&x){for(auto v:x)if(v)return true;return false;}
bool supports(const Bits&x,int k){return (x[k/64]>>(k%64))&1;}
Perm compose(const Perm&x,const Perm&y){Perm z{};for(int i=0;i<n;i++)z[i]=x[y[i]];return z;}
Perm inverse(const Perm&x){Perm z{};for(int i=0;i<n;i++)z[x[i]]=i;return z;}

void recipes(int depth,Perm t,vector<int> pairs,map<string,Recipe>&dst){
 if(depth==m){dst.emplace(code(t),Recipe{t,pairs});return;}
 for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
  swap(t[x],t[y]);pairs.push_back(x);pairs.push_back(y);
  recipes(depth+1,t,pairs,dst);pairs.pop_back();pairs.pop_back();swap(t[x],t[y]);
 }
}
bool build_relatives(){
 Perm id{};iota(id.begin(),id.begin()+n,0);map<string,Recipe> distinct;
 recipes(0,id,{},distinct);for(auto&[_,r]:distinct)D.push_back(r);
 map<string,int> index;int blocks=(D.size()+63)/64;
 for(int i=0;i<int(D.size());i++){
  if(expired())return false;Perm inv=inverse(D[i].t);
  for(int j=0;j<int(D.size());j++){
   Perm v=compose(inv,D[j].t);string k=code(v);auto it=index.find(k);int where;
   if(it==index.end()){where=rels.size();index.emplace(k,where);rels.push_back({v,Bits(blocks)});}
   else where=it->second;
   rels[where].support[i/64]|=uint64_t(1)<<(i%64);
  }
 }
 return true;
}
bool isomorphic(int b,int s,int c,int t,int length){
 array<int,12>forward,back;forward.fill(-1);back.fill(-1);
 for(int k=0;k<length;k++){
  int x=ct[b][s+k],y=ct[c][t+k];
  if((forward[x]>=0&&forward[x]!=y)||(back[y]>=0&&back[y]!=x))return false;
  forward[x]=y;back[y]=x;
 }return true;
}
void build_geometries(){
 for(int s1=6;s1+mm+off1<=int(ct[1].size());s1++)
 for(int s2=6;s2+mm+off2<=int(ct[2].size());s2++)for(int child=0;child<3;child++){
  array<int,4>b{1,1,2,2},st{s1,s1+off1,s2,s2+off2};bool ok=true;
  for(int i=0;i<4&&ok;i++)for(int j=i+1;j<4&&ok;j++){
   int skip=((i%2==0&&st[i]==6&&child==b[i])||(j%2==0&&st[j]==6&&child==b[j]))?1:0;
   if(!isomorphic(b[i],st[i]+skip,b[j],st[j]+skip,mm-skip))ok=false;
  }
  if(ok)geometries.push_back({s1,s2,child});
 }
}
// Necessary source support, evaluated on partial text. All full source factors
// are checked by the unchanged exact Fraction evaluator after native export.
bool partial_source(const State&st){
 for(int b=0;b<9;b++)for(int c=b+1;c<9;c++){
  int z=min(st.text[b].size(),st.text[c].size()),w=prefix[b][c];
  for(int t=0;t<min(z,w+1);t++)
   if((st.text[b][t]==st.text[c][t])!=(t<w))return false;
 }
 for(const auto&g:geometries){
  array<int,4>b{1,1,2,2},s{g.s1,g.s1+off1,g.s2,g.s2+off2};bool ok=true;
  for(int k=0;k<mm&&ok;k++){
   int token=-1;
   for(int i=0;i<4;i++){
    if(k==0&&i%2==0&&s[i]==6&&g.child==b[i])continue;
    if(s[i]+k>=int(st.text[b[i]].size()))continue;
    int v=st.text[b[i]][s[i]+k];if(token>=0&&token!=v){ok=false;break;}token=v;
   }
  }
  if(ok)return true;
 }return false;
}
bool nodouble(int j,const Perm&u){for(int r:readers)if(u[r]==readers[j])return false;return true;}
int at_reader(const Perm&d,int card){for(int j=0;j<a;j++)if(d[readers[j]]==card)return j;return -1;}
bool advance(State&st){
 for(int b=0;b<9;b++)while(st.at[b]<int(ct[b].size())){
  int t=st.at[b],j=at_reader(st.d[b],ct[b][t]);if(j<0)return false;
  if(chosen[j]<0&&t+1<int(ct[b].size()))break;
  st.text[b].push_back(j);++st.at[b];
  if(t+1<int(ct[b].size()))st.d[b]=compose(st.d[b],U[j]);
 }
 return partial_source(st);
}
// Conditional on equal next plaintext, e d^-1 must map the next observed card.
// This forces a common Uj[Rk] entry, without guessing the unseen complete deck.
bool forced_pairs(const State&st,int action){
 for(int b=0;b<9;b++){
  int t=st.at[b];if(t+1>=int(ct[b].size())||at_reader(st.d[b],ct[b][t])!=action)continue;
  for(int c=b+1;c<9;c++){
   if(st.at[c]!=t||t+1>=int(ct[c].size())||t+1>=prefix[b][c])continue;
   if(at_reader(st.d[c],ct[c][t])!=action)continue;
   ++paired_tests;
   if(inverse(st.d[b])[ct[b][t+1]]!=inverse(st.d[c])[ct[c][t+1]]){++forced_rejections;return false;}
  }
 }return true;
}
bool endpoint(const State&st,int j,const Perm&u){
 ++endpoint_tests;State look=st;
 for(int b=0;b<9;b++){
  int t=st.at[b];if(t+1>=int(ct[b].size())||at_reader(st.d[b],ct[b][t])!=j)continue;
  int demanded=inverse(st.d[b])[ct[b][t+1]],next=-1;
  for(int k=0;k<a;k++)if(u[readers[k]]==demanded)next=k;
  if(next<0)return false;
  look.text[b].push_back(j);look.text[b].push_back(next);
 }
 return partial_source(look);
}
void record(State&st,const Bits&compatible){
 ++leaves;int t0=-1;array<Perm,6>all=U;vector<vector<int>>pairs(a);Perm s{};
 for(int q=0;q<int(D.size());q++)if(supports(compatible,q)){
  s=compose(U0,inverse(D[q].t));bool ok=true;
  for(int j=0;j<a;j++){
   bool found=false;
   for(auto&r:D){Perm u=compose(s,r.t);
    if((chosen[j]>=0&&code(u)!=code(U[j]))||!nodouble(j,u))continue;
    all[j]=u;pairs[j]=r.pairs;found=true;break;
   }
   if(!found){ok=false;break;}
  }
  if(ok){t0=q;break;}
 }
 if(t0<0)return;
 array<int,6>names;names.fill(-1);int count=0;string text;
 for(auto&row:st.text)for(int v:row){if(names[v]<0)names[v]=count++;text+=char('0'+names[v]);}
 if(!catalogue.insert(text).second)return;
 // Export key in the same canonical alphabet as the returned plaintext.
 for(int j=0;j<a;j++)if(names[j]<0)names[j]=count++;
 vector<int>rr(a);vector<vector<int>>pp(a);
 for(int j=0;j<a;j++){rr[names[j]]=readers[j];pp[names[j]]=pairs[j];}
 output<<text<<'\t'<<join(asvec(s))<<'\t'<<join(rr);
 for(auto&p:pp)output<<'\t'<<join(p);output<<'\n';output.flush();
}
void extend(State st,Bits compatible){
 if((++nodes&1023)==0&&expired())return;
 if(timedout||!advance(st))return;
 array<int,6>blocked{};bool done=true;
 for(int b=0;b<9;b++)if(st.at[b]<int(ct[b].size())){
  done=false;int j=at_reader(st.d[b],ct[b][st.at[b]]);if(j<0)return;++blocked[j];
 }
 if(done){record(st,compatible);return;}
 int selected=-1;vector<int>options;
 for(int j=0;j<a;j++)if(blocked[j]){
  if(!forced_pairs(st,j))return;vector<int>candidate;
  for(int k=0;k<int(rels.size());k++){
   if((++action_candidates&8191)==0&&expired())return;
   Bits remaining=intersect(compatible,rels[k].support);if(!nonempty(remaining))continue;
   Perm u=compose(U0,rels[k].v);if(nodouble(j,u)&&endpoint(st,j,u))candidate.push_back(k);
  }
  if(candidate.empty())return;
  if(selected<0||candidate.size()<options.size()){selected=j;options=move(candidate);}
 }
 for(int k:options){
  chosen[selected]=k;U[selected]=compose(U0,rels[k].v);
  extend(st,intersect(compatible,rels[k].support));chosen[selected]=-1;
  if(timedout)return;
 }
}
void reader_sets(vector<int>rest,int at,int needed,vector<int>&selected){
 if(timedout)return;
 if(needed){for(int k=at;k+needed<=int(rest.size());k++){
  selected.push_back(rest[k]);reader_sets(rest,k+1,needed-1,selected);selected.pop_back();if(timedout)return;
 }return;}
 readers={ct[0][0]};readers.insert(readers.end(),selected.begin(),selected.end());
 iota(U0.begin(),U0.begin()+n,0);
 Bits all((D.size()+63)/64,~uint64_t(0));
 do{
  if((++permutations&255)==0&&expired())return;
  if(!nodouble(0,U0))continue;
  U[0]=U0;chosen.fill(-1);chosen[0]=0;
  State st;for(auto&d:st.d)iota(d.begin(),d.begin()+n,0);
  if(!endpoint(st,0,U0))continue;
  extend(st,all);if(timedout)return;
 }while(next_permutation(U0.begin(),U0.begin()+n));
}
int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream input(argv[1]);output.open(argv[2]);cap=stod(argv[3]);begin_time=Clock::now();
 input>>n>>a>>f>>m;if(n>11||a>6||m>2)return 3;
 for(auto&row:ct){int l;input>>l;row.resize(l);for(int&v:row)input>>v;}
 input>>mm>>off1>>off2;for(int b=0;b<9;b++)for(int c=b+1;c<9;c++){input>>prefix[b][c];prefix[c][b]=prefix[b][c];}
 build_geometries();
 if(!geometries.empty()&&build_relatives()){
  vector<int>rest,selected;for(int x=0;x<n;x++)if(x!=ct[0][0])rest.push_back(x);
  reader_sets(rest,0,a-1,selected);
 }
 cerr<<"{\"complete\":"<<(timedout?"false":"true")<<",\"final_status\":\""<<(timedout?"UNKNOWN":"INFEASIBLE")
 <<"\",\"seconds\":"<<elapsed()<<",\"physical_classes\":"<<catalogue.size()<<",\"nodes\":"<<nodes
 <<",\"U0_permutations\":"<<permutations<<",\"relative_actions\":"<<rels.size()<<",\"recipes\":"<<D.size()
 <<",\"endpoint_tests\":"<<endpoint_tests<<",\"paired_tests\":"<<paired_tests<<",\"forced_rejections\":"<<forced_rejections
 <<",\"action_candidates\":"<<action_candidates<<",\"leaves\":"<<leaves<<",\"isomorphic_geometries\":"<<geometries.size()<<"}\n";
}
