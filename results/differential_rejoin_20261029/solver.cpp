#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
const int N=83; using Perm=array<uint8_t,N>;
struct Model{vector<int> read;vector<array<array<int,2>,8>> swaps;vector<Perm> u,iv;vector<vector<int>> pt;double score=-1,bal=-1;};
struct Pair{int i,j,d,n;vector<int> y;};
int A,mode;mt19937_64 rng;vector<int> lengths;vector<Pair> pairs;vector<vector<pair<int,int>>> groups;vector<vector<int>> groupid;vector<double> lm;int positives=0,negatives=0;
int prefix(int i,int j){if(i==j)return 999;const int p[36]={24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20};int k=0;for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){if((a==i&&b==j)||(a==j&&b==i))return p[k];k++;}return -1;}
int below(int n){return rng()%n;}
void action(Model&m,int a){Perm t{};iota(t.begin(),t.end(),0);for(auto e:m.swaps[a])swap(t[e[0]],t[e[1]]);for(int x=0;x<N;x++)m.u[a][x]=(t[x]+1)%N;for(int x=0;x<N;x++)m.iv[a][m.u[a][x]]=x;}
bool legal(const Model&m){for(int a=0;a<A;a++)for(int b=0;b<A;b++)if(m.u[a][m.read[b]]==m.read[a])return false;return true;}
bool independent(const vector<int>&r){for(int a=0;a<A;a++)for(int b=0;b<A;b++)if(a!=b&&(r[a]==r[b]||(r[a]+1)%N==r[b]))return false;return true;}
void randomLetter(Model&m,int a){for(;;){for(auto&e:m.swaps[a]){e[0]=below(N);e[1]=below(N-1);if(e[1]>=e[0])e[1]++;}action(m,a);bool ok=true;for(int b=0;b<A;b++)if(m.u[a][m.read[b]]==m.read[a])ok=false;if(ok)return;}}
void randomKey(Model&m){m.read.resize(A);int extra=N-2*A;vector<int>bars(extra+A-1);iota(bars.begin(),bars.end(),0);shuffle(bars.begin(),bars.end(),rng);bars.resize(A-1);sort(bars.begin(),bars.end());int last=-1,pos=below(N);for(int a=0;a<A;a++){m.read[a]=pos%N;int end=a==A-1?extra+A-1:bars[a];pos+=2+end-last-1;last=end;}shuffle(m.read.begin(),m.read.end(),rng);m.swaps.resize(A);m.u.resize(A);m.iv.resize(A);for(int a=0;a<A;a++)randomLetter(m,a);}
vector<uint8_t> evaluate(Model&m,bool keep=false){double tp=0,tn=0;vector<uint8_t> pred;if(keep)pred.reserve(4000);for(const auto&p:pairs){Perm d{};iota(d.begin(),d.end(),0);for(int t=p.d;t<p.n;t++){const int a=m.pt[p.i][t],b=m.pt[p.j][t];const bool y=d[m.read[b]]==m.read[a];if(t>p.d){if(keep)pred.push_back(y);const int v=p.y[t-p.d-1];if(v==1)tp+=y;else if(v==0)tn+=!y;}Perm z{};for(int x=0;x<N;x++)z[x]=m.iv[a][d[m.u[b][x]]];d=z;}}
 m.bal=.5*(tp/max(1,positives)+tn/max(1,negatives));double l=0;int c=0;for(const auto&r:m.pt)for(int t=1;t<(int)r.size();t++){l+=lm[r[t-1]*A+r[t]];c++;}m.score=m.bal+.001*l/max(1,c);return pred;}
uint64_t modelhash(const Model&m){uint64_t h=1469598103934665603ULL;for(auto v:m.read)h=(h^v)*1099511628211ULL;for(auto&s:m.swaps)for(auto e:s)for(int v:e)h=(h^v)*1099511628211ULL;for(auto&r:m.pt)for(int v:r)h=(h^v)*1099511628211ULL;return h;}
int main(int argc,char**argv){ifstream f(argv[1]);double seconds;uint64_t seed;f>>A>>mode>>seconds>>seed;rng.seed(seed);lengths.resize(9);for(int&v:lengths)f>>v;Model initial;initial.pt.resize(9);for(int i=0;i<9;i++){initial.pt[i].resize(lengths[i]);for(int&v:initial.pt[i])f>>v;}
 int ng;f>>ng;groups.resize(ng);groupid.resize(9);for(int i=0;i<9;i++){groupid[i].resize(lengths[i]);for(int t=0;t<lengths[i];t++){int g;f>>g;groupid[i][t]=g;groups[g].push_back({i,t});}}
 lm.resize(A*A);for(double&v:lm)f>>v;int np;f>>np;for(int k=0;k<np;k++){Pair p;f>>p.i>>p.j>>p.d>>p.n;p.y.resize(p.n-p.d-1);for(int&v:p.y){f>>v;positives+=v==1;negatives+=v==0;}pairs.push_back(p);}if(!f){cerr<<"bad input\n";return 2;}
 const auto start=chrono::steady_clock::now();auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};randomKey(initial);evaluate(initial);Model current=initial;vector<Model>pool{initial};vector<uint64_t>hashes{modelhash(initial)};uint64_t evals=1,proposals=0,accepts=0;int restarts=0;
 auto save=[&](const Model&m){if(pool.size()==8&&m.score<=pool.back().score)return;uint64_t h=modelhash(m);if(find(hashes.begin(),hashes.end(),h)!=hashes.end())return;pool.push_back(m);sort(pool.begin(),pool.end(),[](auto&a,auto&b){return a.score>b.score;});if(pool.size()>8)pool.pop_back();hashes.clear();for(auto&v:pool)hashes.push_back(modelhash(v));};
 while(elapsed()<seconds){if(proposals&&proposals%256==0){current=initial;randomKey(current);evaluate(current);evals++;restarts++;save(current);}Model next=current;int kind=below(100);bool ok=true;
 if(kind<65){int a=below(A),j=below(8),e=below(2),v=below(N-1);int other=next.swaps[a][j][1-e];if(v>=other)v++;next.swaps[a][j][e]=v;action(next,a);for(int b=0;b<A;b++)if(next.u[a][next.read[b]]==next.read[a])ok=false;}
 else if(kind<75){randomLetter(next,below(A));}
 else if(kind<90||mode==0){next.read[below(A)]=below(N);ok=independent(next.read)&&legal(next);}
 else{int g=below(groups.size()),v=below(A);for(auto [i,t]:groups[g]){if(mode==1||t<=24)for(int j=0;j<9;j++)if(t<lengths[j]&&groupid[j][t]!=g&&(mode==1||prefix(i,j)==t)&&next.pt[j][t]==v)ok=false;}if(ok)for(auto [i,t]:groups[g])next.pt[i][t]=v;}
 proposals++;if(!ok)continue;evaluate(next);evals++;save(next);double temperature=.004*(1.-(proposals%256)/256.)+.0005;if(next.score>=current.score||generate_canonical<double,53>(rng)<exp((next.score-current.score)/temperature)){current=move(next);accepts++;}}
 vector<double>average;for(auto&m:pool){if(!legal(m)||!independent(m.read))return 3;auto p=evaluate(m,true);vector<vector<int>>cipher(9);for(int i=0;i<9;i++){Perm d{};iota(d.begin(),d.end(),0);for(int a:m.pt[i]){cipher[i].push_back(d[m.read[a]]);Perm z{};for(int x=0;x<N;x++)z[x]=d[m.u[a][x]];d=z;}}size_t ix=0;for(auto&pr:pairs)for(int t=pr.d+1;t<pr.n;t++){if(p[ix++]!=(cipher[pr.i][t]==cipher[pr.j][t])){cerr<<"physical prediction mismatch";return 4;}}
if(average.empty())average.assign(p.size(),0);for(size_t i=0;i<p.size();i++)average[i]+=double(p[i])/pool.size();}
 ofstream out(argv[2]);out<<setprecision(12)<<"{\"seconds\":"<<elapsed()<<",\"proposals\":"<<proposals<<",\"evaluations\":"<<evals<<",\"accepted\":"<<accepts<<",\"restarts\":"<<restarts<<",\"physical_prediction_check\":true,\"legal_all_pool\":true,\"pool_size\":"<<pool.size()<<",\"best_training_balanced_accuracy\":"<<pool[0].bal<<",\"best_objective\":"<<pool[0].score<<",\"predictions\":[";for(size_t i=0;i<average.size();i++){if(i)out<<",";out<<average[i];}auto&b=pool[0];out<<"],\"best_read\":[";for(int a=0;a<A;a++){if(a)out<<",";out<<b.read[a];}out<<"],\"best_swaps\":[";for(int a=0;a<A;a++){if(a)out<<",";out<<"[";for(int j=0;j<8;j++){if(j)out<<",";out<<"["<<b.swaps[a][j][0]<<","<<b.swaps[a][j][1]<<"]";}out<<"]";}out<<"],\"best_plaintext\":[";for(int i=0;i<9;i++){if(i)out<<",";out<<"[";for(int t=0;t<lengths[i];t++){if(t)out<<",";out<<b.pt[i][t];}out<<"]";}out<<"]}\n";
}
