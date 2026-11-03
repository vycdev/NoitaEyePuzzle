// Language-ranked free-naming puzzle decoder. One thread. No language floor.
// Reuse the pinned physical short-rule definitions, and expose972 for controls.
#include "fnc972_engine.cpp"
#include <cmath>
#include <fstream>
#include <cstdint>
struct BState {
 array<unsigned char,1027> pt{};
 array<signed char,83> q{};
 array<unsigned char,6> w{};
 unsigned char mask=0,done=0;
 bool truthtext=true,truthkey=true;
 double score=0;
 uint64_t ph=0,qh=0,h=0;
 BState(){q.fill(-1);}
};
static uint64_t mix977(uint64_t x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
static void hash977(BState&v){v.h=mix977(v.ph)^mix977(v.qh)^mix977(v.mask+257*v.done);for(int j=0;j<6;j++)if(v.mask&(1<<j))v.h^=mix977(100000+j*100+v.w[j]);}
static bool equal977(const BState&a,const BState&b){return a.mask==b.mask&&a.done==b.done&&a.w==b.w&&a.q==b.q&&a.pt==b.pt;}
static bool better977(const BState&a,const BState&b){
 if(a.score!=b.score)return a.score>b.score;if(a.h!=b.h)return a.h<b.h;
 if(a.mask!=b.mask)return a.mask<b.mask;if(a.done!=b.done)return a.done<b.done;
 if(a.w!=b.w)return a.w<b.w;if(a.q!=b.q)return a.q<b.q;return a.pt<b.pt;
}
struct Beam977 {
 Search s;int width;const float*lm;const int*truth;const int*trueword;const int*trueq;int forceword;
 vector<pair<int,int>>ev;vector<BState>beam;uint64_t expansions=0,dedup=0,prunes=0,waves=0;
 uint64_t exit_event=0,exit_body=0,exit_pos=0,exit_first=0,exit_rank=0,exit_micro=0,exit_candidates=0;
 uint64_t text_exit_event=0,text_exit_rank=0,peak=0,maxrank=0;bool timeout=false,exhaustive=true;
 Clock::time_point start;double cap;uint64_t maxexp;int deepest=0;Emit emit;int leaves=0;
 bool tick(){expansions++;if(expansions>maxexp||((expansions&255)==1&&chrono::duration<double>(Clock::now()-start).count()>=cap)){timeout=true;return false;}return true;}
 void load(const BState&v){for(int j=0;j<6;j++)s.w[j]=v.w[j];for(int j=0;j<s.total;j++)s.pt[j]=v.pt[j];}
 double score(const BState&v,int b,int t,int a){if(!lm)return 0;int n=min(4,t+1),ix=0,off=0,pow=s.A;for(int j=1;j<n;j++){off+=pow;pow*=s.A;}for(int j=t-n+1;j<t;j++)ix=ix*s.A+v.pt[s.off[b]+j];ix=ix*s.A+a;return lm[off+ix];}
 void completions(BState v,int j){
  if(!tick())return;while(j<6&&(v.mask&(1<<j)))j++;
  if(j<6){for(int x=0;x<s.radix[j]&&!timeout;x++)if(!forceword||x==trueword[j]){auto u=v;u.w[j]=x;u.mask|=1<<j;completions(move(u),j+1);}return;}
  for(int k=0;k<6;k++)s.w[k]=v.w[k];for(int k=0;k<s.N;k++)s.q[k]=v.q[k];fill(s.occ,s.occ+s.N,-1);for(int k=0;k<s.N;k++)if(s.q[k]>=0)s.occ[s.q[k]]=k;for(int k=0;k<s.total;k++)s.pt[k]=v.pt[k];
  if(s.N<83)emitq(0);else if(s.complete_matching(0)){emit(s.w,s.q,s.pt,s.total);leaves++;}
 }
 void emitq(int c){while(c<s.N&&s.q[c]>=0)c++;if(c==s.N){emit(s.w,s.q,s.pt,s.total);leaves++;return;}for(int p=0;p<s.N;p++)if(s.occ[p]<0&&s.permitted(c,p)){s.q[c]=p;s.occ[p]=c;emitq(c+1);s.q[c]=-1;s.occ[p]=-1;}}
 // Emit complete legal children in descending language score. Word digits
 // have no score; their ties use the deterministic972 local-digit DFS order.
 // This avoids a width*A*word-radix materialized frontier. At B+1 distinct
 // children, every unvisited candidate has no better language score.
 vector<BState> children;vector<string> signatures;bool full=false;
 unordered_map<uint64_t,vector<int>> seenchildren;
 void accept(BState u){
  hash977(u);auto& bucket=seenchildren[u.h];
  for(int j:bucket)if(equal977(children[j],u)){dedup++;return;}
  bucket.push_back(children.size());children.push_back(move(u));
  if(children.size()>(size_t)width)full=true;
 }
 void legalchild(BState v,int b,int t){
  if(full||timeout||!tick())return;load(v);int site,a=v.pt[s.off[b]+t];
  unsigned missing=s.backward(b,t,a,v.mask,site);
  if(missing){int j=-1;for(int k=0;k<6;k++)if(missing&(1<<k))if(j<0||s.radix[k]<s.radix[j])j=k;
   for(int x=0;x<s.radix[j]&&!full&&!timeout;x++)if(!forceword||x==trueword[j]){BState u=v;u.w[j]=x;u.mask|=1<<j;u.truthkey=v.truthkey&&(!trueword||x==trueword[j]);legalchild(move(u),b,t);}return;}
  int c=s.ct[s.off[b]+t];if(!s.permitted(c,site)||(v.q[c]>=0&&v.q[c]!=site))return;
  for(int d=0;d<s.N;d++)if(d!=c&&v.q[d]==site)return;
  if(v.q[c]<0){v.q[c]=site;v.qh^=mix977(200000+c*100+site);}v.done=1;v.truthkey=v.truthkey&&(!trueq||site==trueq[c]);accept(move(v));
 }
 void run(){
  beam.emplace_back();hash977(beam[0]);
  struct Choice{double score;int parent,a;};
  for(int e=0;e<(int)ev.size()&&!timeout&&!beam.empty();e++){
   auto[b,t]=ev[e];int ix=s.off[b]+t,want=s.known[ix];vector<Choice>choices;
   for(int p=0;p<(int)beam.size();p++)for(int a=0;a<s.A;a++)if(want<0||a==want)choices.push_back({beam[p].score+score(beam[p],b,t,a),p,a});
   sort(choices.begin(),choices.end(),[](const Choice&a,const Choice&b){if(a.score!=b.score)return a.score>b.score;return pair<int,int>{a.parent,a.a}<pair<int,int>{b.parent,b.a};});
   children.clear();seenchildren.clear();full=false;
   for(auto c:choices){BState u=beam[c.parent];u.pt[ix]=c.a;u.score=c.score;u.ph^=mix977(300000+ix*32+c.a);u.done=0;u.truthtext=u.truthtext&&(!truth||c.a==truth[ix]);u.truthkey=u.truthkey&&(!truth||c.a==truth[ix]);legalchild(move(u),b,t);if(full||timeout)break;}
   peak=max(peak,(uint64_t)children.size());waves++;
   if(timeout)break;
   uint64_t kr=0,tr=0;for(size_t j=0;j<children.size();j++){if(!kr&&children[j].truthkey)kr=j+1;if(!tr&&children[j].truthtext)tr=j+1;}
   if(kr)maxrank=max(maxrank,kr);
   if(truth&&!exit_event&&(!kr||kr>(uint64_t)width)){
    exit_event=e+1;exit_body=b;exit_pos=t;exit_rank=kr?kr:(full?width+1:0);exit_micro=0;exit_candidates=children.size();
    int c=s.ct[ix];bool seen=false;for(int k=0;k<e;k++){auto[x,y]=ev[k];if(s.ct[s.off[x]+y]==c)seen=true;}exit_first=!seen;
   }
   if(truth&&!text_exit_event&&(!tr||tr>(uint64_t)width)){text_exit_event=e+1;text_exit_rank=tr?tr:(full?width+1:0);}
   if(full){prunes++;children.resize(width);exhaustive=false;}
   beam=move(children);deepest=e+1;
  }
  if(!timeout&&deepest==(int)ev.size())for(auto v:beam){completions(move(v),0);if(timeout)break;}
 }

};
extern "C" void beam977(int N,int A,int rule,int B,const int*l,const int*ct,const int*known,const int*allowed,int domain,int canonical,int width,double cap,uint64_t maxexp,const float*lm,const int*truth,const int*trueword,const int*trueq,int forceword,Emit emit,uint64_t*st){
 Beam977 z;z.start=Clock::now();z.cap=cap;z.maxexp=maxexp;z.width=width;z.lm=lm;z.truth=truth;z.trueword=trueword;z.trueq=trueq;z.forceword=forceword;z.emit=emit;
 auto&s=z.s;s.N=N;s.A=A;s.rule=rule;s.B=B;s.ct=ct;s.known=known;s.allow=allowed;s.total=0;
 fill(s.bank,s.bank+N,-1);for(int a=0;a<A;a++)s.bank[N*a/A]=a;
 for(int a=0;a<min(A,14);a++)s.supports[0].push_back(N*a/A);for(int p=0;p<N&&s.supports[1].size()<13;p++)if(s.bank[p]<0)s.supports[1].push_back(p);for(auto&v:s.supports)for(int p:v)s.support[p]=true;
 for(int j=0;j<6;j++){int per=rule==1?12:rule==2?(j<3?3:4):rule==3?13:rule==4?16:domain;s.radix[j]=canonical?min(domain,per):domain;}
 int longest=0;for(int b=0;b<B;b++){s.off[b]=s.total;s.len[b]=l[b];s.total+=l[b];longest=max(longest,l[b]);}
 for(int t=0;t<longest;t++)for(int b=0;b<B;b++)if(t<l[b])z.ev.push_back({b,t});
 z.run();uint64_t out[]={z.expansions,z.waves,(uint64_t)z.leaves,(uint64_t)z.deepest,z.prunes,z.peak,(uint64_t)z.timeout,(uint64_t)z.exhaustive,z.exit_event,z.exit_body,z.exit_pos,z.exit_first,z.exit_rank,z.exit_micro,z.exit_candidates,z.text_exit_event,z.text_exit_rank,z.maxrank,(uint64_t)z.beam.size()};copy(out,out+19,st);
}
