// Unknown-key near-class recovery. Input is an explicit synthetic/exported packet;
// this executable has no repository discovery, answer access, or network code.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
double awake_seconds(){
#ifdef _WIN32
 ULONGLONG t;if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("awake clock failure");return t/1e7;
#else
 return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
constexpr int MAXN=83,MAXA=30,MAXM=9,MAXL=160;
struct Awake { Awake(){
#ifdef _WIN32
 if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw runtime_error("temporary sleep request failed");
#endif
} ~Awake(){
#ifdef _WIN32
 SetThreadExecutionState(ES_CONTINUOUS);
#endif
}};
struct Key {array<int,MAXN>s;array<int,MAXA>r,x,y;};
struct Eval {double score=-1e99,lm=0,template_score=0;int repairs=0,valid_prefix=0;array<array<int,MAXL>,MAXM>p{};};
int N,A,M;array<int,MAXM>L;array<array<int,MAXL>,MAXM>C;
int CP[MAXM][MAXM];vector<float> LM;array<array<int,3>,27000> TOP;
uint64_t proposals=0,evaluations=0;mt19937_64 rng;
int ri(int n){return int(rng()%n);} double uniform(){return (rng()>>11)*0x1.0p-53;}
int ix(int h0,int h1,int h2,int a){return ((h0*A+h1)*A+h2)*A+a;}
bool legal(const Key&k){
 bool read[MAXN]={};for(int a=0;a<A;a++){if(k.r[a]<0||k.r[a]>=N||read[k.r[a]])return false;read[k.r[a]]=true;}
 for(int a=0;a<A;a++)if(read[k.s[k.r[a]]])return false;
 for(int a=0;a<A;a++)for(int b=0;b<A;b++){int p=k.r[b];if(p==k.x[a])p=k.y[a];else if(p==k.y[a])p=k.x[a];if(k.s[p]==k.r[a])return false;}
 return true;
}
Key randomkey(){
 Key k{};array<int,MAXN>v,w; iota(v.begin(),v.end(),0);shuffle(v.begin(),v.begin()+N,rng);
 for(int a=0;a<A;a++)k.r[a]=v[a];
 vector<int>outside(v.begin()+A,v.begin()+N);shuffle(outside.begin(),outside.end(),rng);
 k.s.fill(-1);bool used[MAXN]={};for(int a=0;a<A;a++){k.s[k.r[a]]=outside[a];used[outside[a]]=true;}
 vector<int>rest;for(int p=0;p<N;p++)if(!used[p])rest.push_back(p);shuffle(rest.begin(),rest.end(),rng);int j=0;for(int p=0;p<N;p++)if(k.s[p]<0)k.s[p]=rest[j++];
 for(int a=0;a<A;a++){k.x[a]=k.y[a]=-1;if(ri(2)){do{k.x[a]=ri(N);k.y[a]=ri(N);}while(k.x[a]==k.y[a]||!legal(k));if(k.x[a]>k.y[a])swap(k.x[a],k.y[a]);}}
 return k;
}
bool mutate(Key&k){
 int kind=ri(100),a=ri(A),b=ri(A),x=ri(N),y=ri(N);
 if(kind<40){if(x==y)return false;swap(k.s[x],k.s[y]);}
 else if(kind<60){k.r[a]=x;}
 else if(kind<72){if(a==b)return false;swap(k.r[a],k.r[b]);swap(k.x[a],k.x[b]);swap(k.y[a],k.y[b]);}
 else if(kind<96){if(ri(5)==0)k.x[a]=k.y[a]=-1;else{if(x==y)return false;if(k.x[a]>=0&&ri(2)){if(ri(2))x=k.x[a];else y=k.y[a];}if(x==y)return false;k.x[a]=min(x,y);k.y[a]=max(x,y);}}
 else{int z=ri(N);if(x==y||x==z||y==z)return false;swap(k.s[x],k.s[y]);swap(k.s[y],k.s[z]);}
 return legal(k);
}
Eval evaluate(const Key&k,bool soft=true){
 ++evaluations;Eval out;out.score=0;int inv[MAXN],owner[MAXN];fill(owner,owner+N,-1);
 for(int p=0;p<N;p++)inv[k.s[p]]=p;for(int a=0;a<A;a++)owner[k.r[a]]=a;
 for(int m=0;m<M;m++){
  int pos[MAXN],card[MAXN];iota(pos,pos+N,0);iota(card,card+N,0);int h0=A-1,h1=A-1,h2=A-1;bool prefix=true;
  for(int t=0;t<L[m];t++){
   int label=C[m][t],slot=pos[label],a=owner[slot],forced=-1;bool banned[MAXA]={};
   for(int j=0;j<m;j++)if(t<L[j]){if(t<CP[m][j])forced=out.p[j][t];else if(t==CP[m][j])banned[out.p[j][t]]=true;}
   if(forced>=0)a=forced;
   else if(a<0||banned[a]){
    a=-1;double best=-1e99;int context=(h0*A+h1)*A+h2;
    for(int v=0;v<A;v++)if(!banned[v]){double s=LM[context*A+v];
     // A fixed weak source-template preference, independent of any answers.
     if(m&&t>=32&&t<L[0]&&out.p[0][t]==v)s+=.35;
     if(s>best){best=s;a=v;}}
   }
   if(a<0){out.score=-1e99;return out;}
   if(slot!=k.r[a]){
    ++out.repairs;prefix=false;if(!soft){out.score=-1e99;return out;}
    int other=card[k.r[a]];swap(pos[label],pos[other]);swap(card[slot],card[k.r[a]]);
   }else if(prefix)++out.valid_prefix;
   out.p[m][t]=a;out.lm+=LM[ix(h0,h1,h2,a)];h0=h1;h1=h2;h2=a;
   // Card positions obey inverse(T) o inverse(S); T is its own inverse.
   for(int v=0;v<N;v++){int p=inv[pos[v]];if(p==k.x[a])p=k.y[a];else if(p==k.y[a])p=k.x[a];pos[v]=p;card[p]=v;}
  }
 }
 for(int m=1;m<M;m++){
  double best=0;for(int shift=-24;shift<=24;shift++){
   int matches=0,n=0;for(int t=32;t<L[m];t++){int j=t+shift;if(j>=32&&j<L[0]){matches+=out.p[m][t]==out.p[0][j];++n;}}
   if(n>=32)best=max(best,double(matches)-double(n)/A);
  }out.template_score+=best;
 }
 out.score=out.lm-12.0*out.repairs+.8*out.template_score;
 return out;
}
void writeout(const string&path,const Key&k,const Eval&e,double seconds,bool complete,uint64_t swaps,uint64_t restarts){
 ofstream f(path);f.precision(16);f<<"{\"score\":"<<e.score<<",\"language_log_probability\":"<<e.lm<<",\"template_score\":"<<e.template_score<<",\"repairs\":"<<e.repairs<<",\"valid_prefix_sum\":"<<e.valid_prefix<<",\"seconds\":"<<seconds<<",\"complete_budget\":"<<(complete?"true":"false")<<",\"proposals\":"<<proposals<<",\"evaluations\":"<<evaluations<<",\"accepted_tempering_swaps\":"<<swaps<<",\"restarts\":"<<restarts<<",\"key\":{\"S\":[";
 for(int p=0;p<N;p++){if(p)f<<',';f<<k.s[p];}f<<"],\"read\":[";for(int a=0;a<A;a++){if(a)f<<',';f<<k.r[a];}f<<"],\"transpositions\":[";for(int a=0;a<A;a++){if(a)f<<',';f<<'['<<k.x[a]<<','<<k.y[a]<<']';}f<<"]},\"plaintext\":[";
 for(int m=0;m<M;m++){if(m)f<<',';f<<'[';for(int t=0;t<L[m];t++){if(t)f<<',';f<<e.p[m][t];}f<<']';}f<<"]}\n";
}
void load(const string&packet,const string&model){
 ifstream f(packet);f>>N>>A>>M;if(N>MAXN||A>MAXA||M>MAXM||N<2*A)throw runtime_error("unsupported dimensions");
 for(int m=0;m<M;m++){f>>L[m];if(L[m]>MAXL)throw runtime_error("length");}for(int m=0;m<M;m++)for(int t=0;t<L[m];t++){f>>C[m][t];if(C[m][t]<0||C[m][t]>=N)throw runtime_error("cipher label");}
 if(!f)throw runtime_error("packet read");for(int i=0;i<M;i++)for(int j=0;j<M;j++){int t=0;while(t<min(L[i],L[j])&&C[i][t]==C[j][t])++t;CP[i][j]=t;}
 LM.resize(A*A*A*A);ifstream g(model,ios::binary);g.read(reinterpret_cast<char*>(LM.data()),LM.size()*sizeof(float));if(!g)throw runtime_error("model read");
}
int main(int argc,char**argv){try{
 Awake awake;if(argc<6){cerr<<"packet model seconds seed output [supplied-key]\n";return 2;}load(argv[1],argv[2]);double limit=stod(argv[3]);rng.seed(stoull(argv[4]));string output=argv[5];
 if(argc==7){Key k;ifstream f(argv[6]);for(int p=0;p<N;p++)f>>k.s[p];for(int a=0;a<A;a++)f>>k.r[a];for(int a=0;a<A;a++)f>>k.x[a]>>k.y[a];if(!f||!legal(k))throw runtime_error("key read/legality");auto e=evaluate(k);writeout(output,k,e,0,true,0,0);return 0;}
 double start=awake_seconds(),last=start;
 const char*deadline_env=getenv("NOITA_GATE_AWAKE_DEADLINE");double deadline=deadline_env?stod(deadline_env):1e99;bool complete=true;
 constexpr int CHAINS=12;const double temperatures[CHAINS]={.4,.7,1.2,2,3.5,6,10,18,30,50,85,140};
 array<Key,CHAINS>keys;array<Eval,CHAINS>vals;for(int j=0;j<CHAINS;j++){keys[j]=randomkey();vals[j]=evaluate(keys[j]);}
 Key bestkey=keys[0];Eval best=vals[0];for(int j=1;j<CHAINS;j++)if(vals[j].score>best.score){best=vals[j];bestkey=keys[j];}
 double elapsed=0;uint64_t swaps=0,restarts=0,sweep=0;
 while(elapsed<limit){
  if(awake_seconds()>=deadline){complete=false;break;}
  for(int j=0;j<CHAINS;j++)for(int step=0;step<4;step++){
   Key trial=keys[j];++proposals;if(!mutate(trial))continue;Eval v=evaluate(trial);double delta=v.score-vals[j].score;
   if(delta>=0||uniform()<exp(max(-745.0,delta/temperatures[j]))){keys[j]=trial;vals[j]=v;}
   if(v.score>best.score){best=v;bestkey=trial;}
  }
  if(++sweep%8==0)for(int j=sweep%2;j<CHAINS-1;j+=2){double ratio=(1/temperatures[j]-1/temperatures[j+1])*(vals[j+1].score-vals[j].score);if(ratio>=0||uniform()<exp(max(-745.0,ratio))){swap(keys[j],keys[j+1]);swap(vals[j],vals[j+1]);++swaps;}}
  if(sweep%512==0){int j=CHAINS-1-ri(3);keys[j]=randomkey();vals[j]=evaluate(keys[j]);++restarts;}
  double now=awake_seconds();elapsed=now-start;
  if(now-last>=30){writeout(output+".checkpoint",bestkey,best,elapsed,false,swaps,restarts);cout<<"seconds="<<elapsed<<" repairs="<<best.repairs<<" score="<<best.score<<" evals="<<evaluations<<endl;last=now;}
 }
 writeout(output,bestkey,best,elapsed,complete,swaps,restarts);cout<<"COMPLETE seconds="<<elapsed<<" repairs="<<best.repairs<<" score="<<best.score<<" evals="<<evaluations<<endl;return 0;
 }catch(const exception&e){cerr<<e.what()<<endl;return 1;}}
