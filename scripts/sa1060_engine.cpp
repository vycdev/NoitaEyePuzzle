// Noita short-rule puzzle annealing. Stochastic proposals never certify a key.
#include "sa1060_rules.cpp"
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <set>
#include <functional>
using Clock=chrono::steady_clock;
int N,A,B,rule,mode;double cap;unsigned seed;vector<vector<int>>ct,cr;vector<int>given;int domain[6],bank[83];vector<int>sup[2];vector<float>lm;size_t offsets[6];int order=4;Clock::time_point start;long long proposals=0,evals=0;double seconds(){return chrono::duration<double>(Clock::now()-start).count();}
struct State{array<int,6>w;array<int,83>q;};
struct Action{int sw[32][12],count[32];};
Action actions(const array<int,6>&w){Action a{};for(int z=0;z<A;z++)for(auto&s:sup){auto v=ordering(rule,s.size(),z,w.data());for(int j=0;j+1<(int)v.size()&&j<6;j+=2){a.sw[z][a.count[z]++]=s[v[j]];a.sw[z][a.count[z]++]=s[v[j+1]];}}return a;}
void advance(int *d,int *pos,int&off,int delayed,const Action&act){off++;if(off==N)off=0;if(delayed<0)return;for(int k=0;k<act.count[delayed];k+=2){int x=(act.sw[delayed][k]+off)%N,y=(act.sw[delayed][k+1]+off)%N;swap(d[x],d[y]);pos[d[x]]=x;pos[d[y]]=y;}}
int forklen(int j,int k){if(B!=9)return 2;if(j<3&&k<3)return 24;if(j>=6&&k>=6)return 20;if(j>=3&&k>=3){if((j==4||j>=6)&&(k==4||k>=6))return 9;return 5;}return 2;}
struct Score{double value=-1e99,logp=0;int legal=0,prefix=0,errors=0;bool complete=false;vector<vector<int>>text;};
// A proposal is decoded over all bodies. Off-bank sites receive a nearest-reader
// projection solely for fitness; every such position is an exact-legality error.
Score evaluate(const State&s,const Action&act,bool retain=false){evals++;Score out;out.value=0;vector<vector<int>>all(B);bool perm=true;int seen[83]={};for(int c=0;c<N;c++)if(s.q[c]<0||s.q[c]>=N||seen[s.q[c]]++)perm=false;if(!perm)return out;
 for(int j=0;j<B;j++){int d[83],pos[83],off=0;for(int p=0;p<N;p++)d[p]=pos[p]=p;unsigned context=0;int clen=0;bool prefix=true;
  for(int t=0;t<(int)ct[j].size();t++){
   int site=positive(pos[s.q[ct[j][t]]]-off,N),ix=bank[site],shift=0;for(int k=max(0,t-3);k<t;k++)shift+=all[j][k]+1;
   int forced=-1;if(t<(int)cr[j].size())forced=cr[j][t];for(int k=0;k<j&&forced<0;k++)if(t<forklen(k,j))forced=all[k][t];
   bool legal=ix>=0;int a;
   if(forced>=0){a=forced;legal=legal&&positive(ix-shift,A)==a;}
   else{if(ix<0){int dist=N;for(int z=0;z<A;z++){int delta=abs(site-N*z/A);delta=min(delta,N-delta);if(delta<dist){dist=delta;ix=z;}}}a=positive(ix-shift,A);}
   if(legal)out.legal++;else{out.errors++;prefix=false;}if(prefix)out.prefix++;
   all[j].push_back(a);if(!lm.empty())out.logp+=lm[offsets[clen+1]+context*A+a];
   context=context*A+a;if(clen<order-1)clen++;else{unsigned power=1;for(int k=0;k<order-1;k++)power*=A;context%=power;}
   advance(d,pos,off,t>=3?all[j][t-3]:-1,act);
  }
 }
 out.value=6*out.prefix+12*out.legal+out.logp;out.complete=out.errors==0;if(retain)out.text=std::move(all);return out;
}
bool exact(const State&s,const vector<vector<int>>&pt,const Action&act){int used[83]={};for(int c=0;c<N;c++)if(s.q[c]<0||s.q[c]>=N||used[s.q[c]]++)return false;if((int)pt.size()!=B)return false;
 for(int j=0;j<B;j++){if(pt[j].size()!=ct[j].size())return false;int d[83],pos[83],off=0;for(int p=0;p<N;p++)d[p]=pos[p]=p;
 for(int t=0;t<(int)pt[j].size();t++){int a=pt[j][t],shift=0;if(a<0||a>=A)return false;for(int k=max(0,t-3);k<t;k++)shift+=pt[j][k]+1;
 if(d[(N*((a+shift)%A)/A+off)%N]!=s.q[ct[j][t]])return false;
 if(t<(int)cr[j].size()&&a!=cr[j][t])return false;for(int k=0;k<j;k++)if(t<forklen(k,j)&&t<(int)pt[k].size()&&a!=pt[k][t])return false;
 advance(d,pos,off,t>=3?pt[j][t-3]:-1,act);}}
 return true;}
void output(const string&type,const State&s,const Score&score){cout<<setprecision(12)<<"{\"type\":\""<<type<<"\",\"w\":[";for(int k=0;k<6;k++)cout<<(k?",":"")<<s.w[k];cout<<"],\"q\":[";for(int c=0;c<N;c++)cout<<(c?",":"")<<s.q[c];cout<<"],\"fitness\":"<<score.value<<",\"logp\":"<<score.logp<<",\"legal\":"<<score.legal<<",\"prefix\":"<<score.prefix<<",\"errors\":"<<score.errors<<",\"text\":[";for(int j=0;j<(int)score.text.size();j++){cout<<(j?",":"")<<"[";for(int t=0;t<(int)score.text[j].size();t++)cout<<(t?",":"")<<score.text[j][t];cout<<"]";}cout<<"]}"<<endl;}
mt19937_64 rng;
long long mechanism_moves=0,naming_moves=0,accepted_moves=0;
// Every proposal changes one legal mechanism digit or exactly two naming destinations.
void mutate(State &s,Action &act){
 if(rng()%5==0){int k=rng()%6;if(domain[k]>1){int x=rng()%(domain[k]-1);if(x>=s.w[k])x++;s.w[k]=x;act=actions(s.w);mechanism_moves++;return;}}
 int i=rng()%N,j=rng()%(N-1);if(j>=i)j++;swap(s.q[i],s.q[j]);naming_moves++;
}
int main(int argc,char**argv){ios::sync_with_stdio(false);cin.tie(nullptr);cin>>N>>A>>B>>rule>>cap>>seed>>mode>>order;for(int&v:domain)cin>>v;given.resize(N);for(int&v:given)cin>>v;ct.resize(B);cr.resize(B);for(int j=0;j<B;j++){int n,c;cin>>n>>c;ct[j].resize(n);cr[j].resize(c);for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;}if(!cin||N>83||B>9||A>32)return 2;
 fill(bank,bank+N,-1);for(int a=0;a<A;a++){bank[N*a/A]=a;if(a<14)sup[0].push_back(N*a/A);}for(int p=0;p<N&&sup[1].size()<13;p++)if(bank[p]<0)sup[1].push_back(p);
 size_t total=0,power=1;for(int k=1;k<=order;k++){offsets[k]=total;power*=A;total+=power;}
 if(argc>1&&string(argv[1])!="-"){ifstream f(argv[1],ios::binary|ios::ate);size_t bytes=f.tellg();f.seekg(0);lm.resize(bytes/4);f.read((char*)lm.data(),bytes);if(!f||lm.size()!=total)return 3;}
 start=Clock::now();rng.seed(seed);State best{};Score bestscore;long long keys=0,restarts=0;double bestval=-1e99;
 auto save=[&](const State&s,const Action&a){auto z=evaluate(s,a,true);if(z.value>bestval){bestval=z.value;best=s;bestscore=z;}return z;};
 auto emit=[&](const State&s,const Action&a){auto z=evaluate(s,a,true);if(z.complete&&exact(s,z.text,a)){output("witness",s,z);keys++;return true;}return false;};
 if(mode==1){State s;function<void(int)>enumerate=[&](int k){if(k<6){for(int v=0;v<domain[k];v++){s.w[k]=v;enumerate(k+1);}return;}auto act=actions(s.w);vector<int>q(N);iota(q.begin(),q.end(),0);do{copy(q.begin(),q.end(),s.q.begin());auto z=evaluate(s,act,true);if(z.complete&&exact(s,z.text,act)){output("witness",s,z);keys++;}}while(next_permutation(q.begin(),q.end()));};enumerate(0);}
 else if(mode==3){State s;for(int k=0;k<6;k++)s.w[k]=domain[k]-1;copy(given.begin(),given.end(),s.q.begin());vector<vector<int>>text(B);for(int j=0;j<B;j++){text[j].resize(ct[j].size());for(int&v:text[j])cin>>v;}auto act=actions(s.w);cout<<"{\"type\":\"acceptance\",\"accepted\":"<<(exact(s,text,act)?"true":"false")<<"}"<<endl;}
 else if(mode==2){State s;for(int k=0;k<6;k++)s.w[k]=domain[k]-1;copy(given.begin(),given.end(),s.q.begin());auto act=actions(s.w);save(s,act);emit(s,act);}
 else{
 State initial{};if(mode==4){for(int k=0;k<6;k++)cin>>initial.w[k];copy(given.begin(),given.end(),initial.q.begin());}
 // Exactly eight time slices. Restarts occur within each call, independently of throughput.
 for(int restart=0;restart<8;restart++){
 State s;double begin=seconds(),until=cap*(restart+1)/8.;
 if(mode==4&&restart==0)s=initial;
 else if(restart%2==1&&bestval>-1e98){s=best;Action shake=actions(s.w);for(int k=0;k<2;k++)mutate(s,shake);}
 else{for(int k=0;k<6;k++)s.w[k]=rng()%domain[k];iota(s.q.begin(),s.q.begin()+N,0);shuffle(s.q.begin(),s.q.begin()+N,rng);}
 Action act=actions(s.w);auto current=save(s,act);restarts++;
 if(current.complete&&keys==0)emit(s,act);
 for(int local=0;seconds()<until;local++){
 State trial=s;Action nextact=act;mutate(trial,nextact);proposals++;
 auto score=evaluate(trial,nextact);if(score.value>bestval)save(trial,nextact);
 if(score.complete&&keys==0)emit(trial,nextact);
 // Same 1052 geometric endpoints, one full cycle per timed restart slice.
 double fraction=min(1.,max(0.,(seconds()-begin)/max(.000001,until-begin)));
 double temperature=8*pow(.4/8,fraction),delta=score.value-current.value;
 if(delta>=0||generate_canonical<double,53>(rng)<exp(delta/temperature)){s=trial;act=nextact;current=score;accepted_moves++;}
 }
 }
 }

 if(bestval>-1e98)output("best",best,bestscore);
 cout<<"{\"type\":\"summary\",\"keys\":"<<keys<<",\"proposals\":"<<proposals<<",\"evaluations\":"<<evals<<",\"roots\":"<<0<<",\"root_nodes\":"<<0<<",\"restarts\":"<<restarts<<",\"mechanism_moves\":"<<mechanism_moves<<",\"naming_moves\":"<<naming_moves<<",\"accepted_moves\":"<<accepted_moves<<",\"seconds\":"<<seconds()<<"}"<<endl;
}
