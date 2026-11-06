// NAMEBEAM1112: language-guided glyph naming for literal Noita puzzle decks.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83,B=9;
struct Node {
 array<array<uint8_t,N>,B> deck{};
 array<uint8_t,N> name{}; // glyph -> initial site, 255 means unassigned
 array<uint32_t,B> ctx{};
 uint64_t used0=0,used1=0;
 double score=0,full=0;
 bool truth=false;
};
struct Candidate {double score,full;uint32_t parent;uint8_t rank,origin;bool truth;};
static vector<double> lm;
static size_t off[6];
static int n,A,nb,W,lang,topk;
static int act[2][N];
static vector<vector<int>> ct;
static bool used(const Node&x,int s){return s<64?((x.used0>>s)&1):((x.used1>>(s-64))&1);}
static void assign(Node&x,int g,int s){x.name[g]=s;if(s<64)x.used0|=1ULL<<s;else x.used1|=1ULL<<(s-64);}
static double logp(const Node&x,int b,int t,int r){int k=min(t+1,5);return lang?lm[off[k]+x.ctx[b]*27+r]:0.;}
static void step(Node&x,int b,int r){
 auto old=x.deck[b];for(int s=0;s<n;s++)x.deck[b][s]=old[act[r%2][s]];
 x.ctx[b]=(x.ctx[b]*27+r)%531441;
}
static vector<vector<int>> decode(const array<uint8_t,N>&name){
 vector<vector<int>> p(nb);array<int,N>d{};
 for(int b=0;b<nb;b++){
  for(int g=0;g<n;g++)d[name[g]]=g;
  for(int g:ct[b]){
   int r=0;while(r<A&&d[r]!=g)r++;
   if(r==A)throw runtime_error("output naming fails hard read-bank check");
   p[b].push_back(r);auto old=d;for(int s=0;s<n;s++)d[s]=old[act[r%2][s]];
  }
 }return p;
}
static array<uint8_t,N> complete(array<uint8_t,N> a){
 bool occupied[N]={};for(int g=0;g<n;g++)if(a[g]!=255)occupied[a[g]]=true;
 int s=0;for(int g=0;g<n;g++)if(a[g]==255){while(occupied[s])s++;a[g]=s;occupied[s]=true;}
 return a;
}
static double selector_score(const vector<vector<int>>&p){
 // Match SELECTOR1076's literal body-order accumulation, including roundoff.
 double score=0.;if(!lang)return score;
 for(const auto&row:p){uint32_t ctx=0;for(int t=0;t<int(row.size());t++){
  score+=lm[off[min(t+1,5)]+ctx*27+row[t]];ctx=(ctx*27+row[t])%531441;
 }}return score;
}
int main(int argc,char**argv){
 try{
 if(argc!=5)throw runtime_error("usage native input output model trace");
 auto start=chrono::steady_clock::now();ifstream f(argv[1]);int supplied,hastruth;
 f>>n>>A>>nb>>W>>lang>>topk>>supplied>>hastruth;
 if(!f||n<1||n>N||A<1||A>27||nb<1||nb>B||W<1)throw runtime_error("bad dimensions");
 for(int u=0;u<2;u++)for(int s=0;s<n;s++)f>>act[u][s];
 ct.resize(nb);int longest=0;for(auto&row:ct){int l;f>>l;row.resize(l);for(int&g:row){f>>g;if(g<0||g>=n)throw runtime_error("bad glyph");}longest=max(longest,l);}
 array<int,N>fixed,truth;fixed.fill(-1);truth.fill(-1);
 if(supplied)for(int g=0;g<n;g++)f>>fixed[g];
 if(hastruth)for(int g=0;g<n;g++)f>>truth[g];
 if(!f)throw runtime_error("truncated input");
 size_t sz=0,power=1;for(int k=1;k<=5;k++){power*=27;off[k]=sz;sz+=power;}
 if(lang){lm.resize(sz);ifstream tab(argv[3],ios::binary);tab.read(reinterpret_cast<char*>(lm.data()),sz*sizeof(double));if(!tab)throw runtime_error("missing language table");}
 Node root,oracle;root.name.fill(255);oracle.name.fill(255);
 for(int b=0;b<nb;b++)for(int s=0;s<n;s++)root.deck[b][s]=oracle.deck[b][s]=s;
 root.truth=hastruth;
 if(supplied){bool u[N]={};for(int g=0;g<n;g++){if(fixed[g]<0||fixed[g]>=n||u[fixed[g]])throw runtime_error("bad supplied naming");u[fixed[g]]=true;assign(root,g,fixed[g]);}}
 vector<Node>beam{root};vector<Candidate>pool;vector<Node>next;
 ofstream tr(argv[4]);tr<<setprecision(17);bool seen[N]={};int depth=0,event=0,drop=-1;uint64_t expansions=0;
 vector<int>firstglyph;
 for(int t=0;t<longest&&!beam.empty();t++)for(int b=0;b<nb&&!beam.empty();b++){
  if(t>=int(ct[b].size()))continue;
  int g=ct[b][t];bool branch=!seen[g]&&!supplied;
  if(!seen[g]){seen[g]=true;depth++;firstglyph.push_back(g);}
  // Only one identical ciphertext-prefix edge contributes to pruning score.
  bool unique=true;for(int j=0;j<b;j++)if(int(ct[j].size())>t&&equal(ct[b].begin(),ct[b].begin()+t+1,ct[j].begin())){unique=false;break;}
  int orank=-1;double osc=0;
  if(hastruth){for(int r=0;r<A;r++)if(oracle.deck[b][r]==truth[g])orank=r;
   if(orank<0)throw runtime_error("telemetry truth is not a physical naming");
   double z=logp(oracle,b,t,orank);oracle.score+=unique*z;oracle.full+=z;osc=oracle.score;step(oracle,b,orank);
  }
  long long trueRank=-1;double best=-1e300,cutoff=-1e300;bool alive=false;size_t before=beam.size();
  if(branch){
   pool.clear();
   for(uint32_t i=0;i<beam.size();i++){
    const Node&x=beam[i];for(int r=0;r<A;r++){
     int s=x.deck[b][r];if(used(x,s))continue;
     double z=logp(x,b,t,r);pool.push_back({x.score+unique*z,x.full+z,i,uint8_t(r),uint8_t(s),x.truth&&s==truth[g]});
    }
   }
   expansions+=pool.size();
   auto cmp=[&](const Candidate&x,const Candidate&y){if(x.score!=y.score)return x.score>y.score;return x.parent!=y.parent?x.parent<y.parent:x.rank<y.rank;};
   auto ti=find_if(pool.begin(),pool.end(),[](const Candidate&c){return c.truth;});
   if(ti!=pool.end()){trueRank=1;for(const auto&c:pool)if(cmp(c,*ti))trueRank++;}
   if(pool.size()>size_t(W)){nth_element(pool.begin(),pool.begin()+W,pool.end(),cmp);pool.resize(W);}
   sort(pool.begin(),pool.end(),cmp);next.clear();next.reserve(pool.size());
   for(const auto&c:pool){Node x=beam[c.parent];assign(x,g,c.origin);x.score=c.score;x.full=c.full;x.truth=c.truth;step(x,b,c.rank);alive|=x.truth;next.push_back(x);}
   if(!pool.empty()){best=pool.front().score;cutoff=pool.back().score;}beam.swap(next);
  }else{
   size_t j=0;for(size_t i=0;i<beam.size();i++){
    Node&x=beam[i];int r=0;while(r<A&&x.deck[b][r]!=x.name[g])r++;
    if(r==A)continue;
    double z=logp(x,b,t,r);x.score+=unique*z;x.full+=z;step(x,b,r);alive|=x.truth;
    if(j!=i)beam[j]=x;j++;
   }beam.resize(j);
   if(!beam.empty()){
    best=max_element(beam.begin(),beam.end(),[](const Node&x,const Node&y){return x.score<y.score;})->score;
    cutoff=min_element(beam.begin(),beam.end(),[](const Node&x,const Node&y){return x.score<y.score;})->score;
    if(alive){trueRank=1;for(const auto&x:beam)if(x.score>osc)trueRank++;}
   }
  }
  if(hastruth&&!alive&&drop<0)drop=depth;
  if(hastruth)tr<<"{\"event\":"<<event<<",\"body\":"<<b<<",\"clock\":"<<t<<",\"glyph\":"<<g<<",\"depth\":"<<depth<<",\"new_glyph\":"<<(branch?"true":"false")<<",\"unique_prefix\":"<<(unique?"true":"false")<<",\"true_rank_in_pool\":"<<trueRank<<",\"true_alive\":"<<(alive?"true":"false")<<",\"true_score\":"<<osc<<",\"best_score\":"<<best<<",\"cutoff_score\":"<<cutoff<<",\"beam_before\":"<<before<<",\"beam_after\":"<<beam.size()<<"}\n";
  event++;
 }
 struct Result{array<uint8_t,N> name;vector<vector<int>>pt;double score,trie;};vector<Result>res;
 for(auto&x:beam){auto a=complete(x.name);auto p=decode(a);double score=selector_score(p);res.push_back({a,std::move(p),score,x.score});}
 sort(res.begin(),res.end(),[](const Result&x,const Result&y){if(x.score!=y.score)return x.score>y.score;if(x.pt!=y.pt)return x.pt<y.pt;return x.name<y.name;});
 long double multiplier=1;int observed=count(seen,seen+n,true);for(int k=2;k<=n-observed;k++)multiplier*=k;
 ofstream out(argv[2]);out<<setprecision(17)<<"{\"status\":\""<<(res.empty()?"BEAM_EMPTY":"COMPLETE_BEAM")<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"observed_glyphs\":"<<observed<<",\"retained_prefixes\":"<<res.size()<<",\"full_naming_count_if_unpruned\":"<<double(res.size()*multiplier)<<",\"expansions\":"<<expansions<<",\"truth_drop_depth\":"<<drop<<",\"top\":[";
 for(int k=0;k<min(topk,int(res.size()));k++){
  if(k)out<<',';const auto&r=res[k];out<<"{\"score\":"<<r.score<<",\"trie_score\":"<<r.trie<<",\"inverse_naming\":[";
  for(int g=0;g<n;g++){if(g)out<<',';out<<int(r.name[g]);}out<<"],\"plaintext\":[";
  for(int b=0;b<nb;b++){if(b)out<<',';out<<'[';for(int t=0;t<int(r.pt[b].size());t++){if(t)out<<',';out<<r.pt[b][t];}out<<']';}out<<"]}";
 }out<<"]}\n";
 }catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;
}
