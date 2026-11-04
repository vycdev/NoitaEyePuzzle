// Interleaved substitution puzzle solver. All candidate tables obey hard quotas.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
extern "C" int solve999(int A,int r,int h,int nb,const int* lengths,const int* cipher,const int* states,const float* lm,int restarts,int steps,uint64_t seed,double cap,int* bestD,int* bestP,double* stats){
 auto begin=chrono::steady_clock::now();int N=accumulate(lengths,lengths+nb,0),V=r*83,Q=A*h;
 if(Q>83||r<1)return -1;
 vector<vector<int>> pos(V),vars(r);vector<int> variable(N),start(N),end(N);int off=0;
 for(int b=0;b<nb;b++){for(int t=0;t<lengths[b];t++){int p=off+t,s=states[p],c=cipher[p];if(s<0||s>=r||c<0||c>=83)return -2;int v=s*83+c;variable[p]=v;pos[v].push_back(p);start[p]=off;end[p]=off+lengths[b];}off+=lengths[b];}
 for(int v=0;v<V;v++)if(!pos[v].empty())vars[v/83].push_back(v);
 for(auto& vs:vars)if((int)vs.size()>Q)return 0;
 vector<vector<int>> affect(V);
 for(int v=0;v<V;v++)if(!pos[v].empty()){
  for(int p:pos[v])for(int e=p;e<min(end[p],p+4);e++)affect[v].push_back(e);
  sort(affect[v].begin(),affect[v].end());affect[v].erase(unique(affect[v].begin(),affect[v].end()),affect[v].end());
 }
 int offsets[5]={0,0,A,A+A*A,A+A*A+A*A*A};
 auto lp=[&](const vector<int>& p,int e){int n=min(4,e-start[e]+1),code=0;for(int j=e-n+1;j<=e;j++)code=code*A+p[j];return double(lm[offsets[n]+code]);};
 mt19937_64 rng(seed);uniform_real_distribution<double> unif(0,1);vector<int> D(V,-1),inv(r*Q,-1),P(N),best(V,-1),besttext(N),marks(N,0),affected;vector<double> sc(N);double bestscore=-1e100;uint64_t proposals=0,accepted=0;int completed=0,tick=0;
 vector<int> freqletters(A);iota(freqletters.begin(),freqletters.end(),0);sort(freqletters.begin(),freqletters.end(),[&](int a,int b){return lm[a]>lm[b];});
 vector<int> active;for(int s=0;s<r;s++)if(!vars[s].empty())active.push_back(s);
 for(int restart=0;restart<restarts;restart++){
  fill(D.begin(),D.end(),-1);fill(inv.begin(),inv.end(),-1);
  for(int s:active){auto vs=vars[s];sort(vs.begin(),vs.end(),[&](int a,int b){return pos[a].size()>pos[b].size();});vector<int> slots(Q);iota(slots.begin(),slots.end(),0);
   if(restart%4==0){sort(slots.begin(),slots.end(),[&](int a,int b){return lm[a/h]>lm[b/h];});}
   else shuffle(slots.begin(),slots.end(),rng);
   for(int j=0;j<(int)vs.size();j++){int v=vs[j];D[v]=slots[j];inv[s*Q+slots[j]]=v;}
  }
  for(int p=0;p<N;p++)P[p]=D[variable[p]]/h;
  double score=0;for(int p=0;p<N;p++){sc[p]=lp(P,p);score+=sc[p];}
  if(score>bestscore){bestscore=score;best=D;besttext=P;}
  for(int step=0;step<steps;step++){
   if((proposals&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-begin).count()>=cap)goto done;
   proposals++;int s=active[rng()%active.size()],a=rng()%Q,b=rng()%Q;if(a==b)continue;int va=inv[s*Q+a],vb=inv[s*Q+b];if(va<0&&vb<0)continue;if(a/h==b/h)continue;
   affected.clear();tick++;for(int v:{va,vb})if(v>=0)for(int e:affect[v])if(marks[e]!=tick){marks[e]=tick;affected.push_back(e);}
   double before=0;for(int e:affected)before+=sc[e];
   if(va>=0)for(int p:pos[va])P[p]=b/h;
   if(vb>=0)for(int p:pos[vb])P[p]=a/h;
   double after=0;for(int e:affected)after+=lp(P,e);double delta=after-before;
   // Repeated cooling cycles permit escaping local language optima.
   double phase=double(step%100000)/99999.0,T=12.0*pow(0.025/12.0,phase);
   if(delta>=0||unif(rng)<exp(delta/T)){
    accepted++;swap(inv[s*Q+a],inv[s*Q+b]);if(va>=0)D[va]=b;if(vb>=0)D[vb]=a;score+=delta;for(int e:affected)sc[e]=lp(P,e);
    if(score>bestscore){bestscore=score;best=D;besttext=P;}
   }else{if(va>=0)for(int p:pos[va])P[p]=a/h;if(vb>=0)for(int p:pos[vb])P[p]=b/h;}
  }
  completed++;
 }
 done:
 // Recount selected score without the incremental objective cache.
 double exact=0;for(int p=0;p<N;p++)exact+=lp(besttext,p);
 for(int v=0;v<V;v++)bestD[v]=best[v];for(int p=0;p<N;p++)bestP[p]=besttext[p];
 stats[0]=exact/N;stats[1]=bestscore/N;stats[2]=double(proposals);stats[3]=double(accepted);stats[4]=completed;stats[5]=chrono::duration<double>(chrono::steady_clock::now()-begin).count();return 1;
}
