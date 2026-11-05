// Noita short-rule puzzle annealing. Stochastic proposals never certify a key.
#include "sa1055_rules.cpp"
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
unsigned needed(int a){if(rule==2)return 63;unsigned m=1u<<(a%6);if(rule==0||rule==5)m|=1u<<((a+1)%6);if(rule==4)m|=1;return m;}
vector<State>roots;State partial;long long rootnodes=0;double rootuntil;mt19937_64 rng;
void rootsearch(unsigned mask){if(roots.size()>=64||seconds()>rootuntil)return;rootnodes++;partial.q.fill(-1);int owner[83];fill(owner,owner+N,-1);
 for(int j=0;j<B;j++)for(int t=0;t<(int)cr[j].size();t++){
 int shift=0;for(int k=max(0,t-3);k<t;k++)shift+=cr[j][k]+1;int site=N*((cr[j][t]+shift)%A)/A;
 for(int k=t-1;k>=0;k--){if(k>=3){int a=cr[j][k-3];bool supported=false;for(auto&s:sup)if(find(s.begin(),s.end(),site)!=s.end())supported=true;
 if(supported){unsigned missing=needed(a)&~mask;if(missing){int digit=__builtin_ctz(missing);vector<int>v(domain[digit]);iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),rng);for(int x:v){partial.w[digit]=x;rootsearch(mask|(1u<<digit));if(roots.size()>=64||seconds()>rootuntil)break;}return;}
 for(auto&s:sup){auto v=ordering(rule,s.size(),a,partial.w.data());for(int h=0;h+1<(int)v.size()&&h<6;h+=2){int x=s[v[h]],y=s[v[h+1]];if(site==x)site=y;else if(site==y)site=x;}}}}
 site=(site+1)%N;}
 int c=ct[j][t];if((partial.q[c]>=0&&partial.q[c]!=site)||(owner[site]>=0&&owner[site]!=c))return;partial.q[c]=site;owner[site]=c;
 }
 // Unused nominal action entries are completed randomly, not inferred.
 for(int k=0;k<6;k++)if(!(mask&(1u<<k)))partial.w[k]=rng()%domain[k];roots.push_back(partial);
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
 bool hascrib=false;for(auto&r:cr)hascrib|=!r.empty();if(hascrib){rootuntil=min(cap*.2,20.);rootsearch(0);}else{partial.q.fill(-1);partial.w.fill(0);roots.push_back(partial);}
 size_t root=0;
 while(seconds()<cap&&keys==0&&!roots.empty()){
 auto r=roots[root++%roots.size()];State s=r;vector<int>free,sites;for(int c=0;c<N;c++)if(s.q[c]<0)free.push_back(c);for(int p=0;p<N;p++)if(find(s.q.begin(),s.q.begin()+N,p)==s.q.begin()+N)sites.push_back(p);
 if(!hascrib)for(int k=0;k<6;k++)s.w[k]=rng()%domain[k];shuffle(sites.begin(),sites.end(),rng);for(int i=0;i<(int)free.size();i++)s.q[free[i]]=sites[i];Action act=actions(s.w);auto current=save(s,act);restarts++;
 if(current.complete&&emit(s,act))break;
 for(int local=0;local<100000&&seconds()<cap&&keys==0;local++){
 State trial=s;Action nextact=act;bool mechanism=!hascrib&&rng()%5==0;
 if(mechanism){int k=rng()%6;trial.w[k]=rng()%domain[k];nextact=actions(trial.w);}else if(free.size()>1){int i=rng()%free.size(),j=rng()%(free.size()-1);if(j>=i)j++;swap(trial.q[free[i]],trial.q[free[j]]);}else break;
 proposals++;auto score=evaluate(trial,nextact);if(score.value>bestval)save(trial,nextact);if(score.complete&&emit(trial,nextact))break;
 double temperature=8*pow(.4/8,double(local%20000)/20000),delta=score.value-current.value;if(delta>=0||generate_canonical<double,53>(rng)<exp(delta/temperature)){s=trial;act=nextact;current=score;}
 }
 }
 }
 if(bestval>-1e98)output("best",best,bestscore);
 cout<<"{\"type\":\"summary\",\"keys\":"<<keys<<",\"proposals\":"<<proposals<<",\"evaluations\":"<<evals<<",\"roots\":"<<roots.size()<<",\"root_nodes\":"<<rootnodes<<",\"restarts\":"<<restarts<<",\"seconds\":"<<seconds()<<"}"<<endl;
}
