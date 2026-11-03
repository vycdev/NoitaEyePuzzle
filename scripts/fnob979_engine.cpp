// Crib-first, constraint-ordered language beam for the Noita puzzle.
// Physical paths and action periods are pinned972 definitions, unchanged.
#include "fnc972_engine.cpp"
#include <cmath>
#include <cstdint>
#include <queue>
struct OState {
 array<unsigned char,1027> pt{};array<signed char,83> q{};
 array<unsigned char,6>w{};array<unsigned char,9>head{};
 unsigned char mask=0;bool truthtext=true,truthkey=true;double score=0;
 uint64_t h=0;int placed=0;
 OState(){q.fill(-1);pt.fill(255);}
};
static uint64_t mix979(uint64_t x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
static void hash979(OState&v){uint64_t h=mix979(v.mask);for(int j=0;j<6;j++)if(v.mask&(1<<j))h^=mix979(10000+j*100+v.w[j]);for(int c=0;c<83;c++)if(v.q[c]>=0)h^=mix979(20000+c*100+v.q[c]);for(int j=0;j<9;j++)h^=mix979(40000+j*200+v.head[j]);for(int j=0;j<1027;j++)if(v.pt[j]!=255)h^=mix979(50000+j*32+v.pt[j]);v.h=h;}
static bool equal979(const OState&a,const OState&b){return a.mask==b.mask&&a.w==b.w&&a.q==b.q&&a.head==b.head&&a.pt==b.pt;}
struct Ordered979 {
 Search s;int width,forceword,fault;const float*lm;const int*truth,*trueword,*trueq;Emit emit;
 vector<OState>beam,children;unordered_map<uint64_t,vector<int>>seen;
 int rep[9][1027];vector<pair<int,int>>cribev;uint64_t expansions=0,waves=0,prunes=0,dedup=0,peak=0,phaseA=0,seeds=0,maxrank=0;
 uint64_t ke=0,kb=0,kp=0,kn=0,kr=0,te=0,tb=0,tp=0,tn=0,tr=0;
 bool timeout=false,memcap=false,full=false,phase_complete=false,failed=false;int leaves=0,deepest=0;Clock::time_point start;double cap;uint64_t maxexp;
 static constexpr size_t seedlimit=800000;
 bool tick(){expansions++;if(expansions>maxexp||((expansions&255)==1&&chrono::duration<double>(Clock::now()-start).count()>=cap)){timeout=true;return false;}return true;}
 void load(const OState&v){for(int j=0;j<6;j++)s.w[j]=v.w[j];for(int j=0;j<s.total;j++)s.pt[j]=v.pt[j];}
 double lp(const OState&v,int b,int t,int a){if(!lm)return 0;int n=min(4,t+1),ix=0,off=0,pow=s.A;for(int j=1;j<n;j++){off+=pow;pow*=s.A;}for(int j=t-n+1;j<t;j++)ix=ix*s.A+v.pt[s.off[b]+j];return lm[off+ix*s.A+a];}
 // Frozen score: mean conditional log probability over all placed body letters.
 // Copies in shared-prefix groups count at their actual body multiplicity.
 double rankscore(const OState&v){return v.placed?v.score/v.placed:0;}
 void mark(OState&v){v.truthtext=true;v.truthkey=true;for(int j=0;j<s.total;j++)if(v.pt[j]!=255&&truth&&v.pt[j]!=truth[j])v.truthtext=false;v.truthkey=v.truthtext;for(int j=0;j<6;j++)if((v.mask&(1<<j))&&trueword&&v.w[j]!=trueword[j])v.truthkey=false;for(int c=0;c<s.N;c++)if(v.q[c]>=0&&trueq&&v.q[c]!=trueq[c])v.truthkey=false;}
 // Exact972 phase A: replay every crib path after each demanded digit binding.
 // No width restriction, language ranking, or beam truncation occurs here.
 void prefix(OState v){
  if(timeout||memcap||!tick())return;phaseA++;v.q.fill(-1);load(v);
  for(auto[b,t]:cribev){int site,a=s.known[s.off[b]+t],c=s.ct[s.off[b]+t];unsigned missing=s.backward(b,t,a,v.mask,site);
   if(missing){int j=-1;for(int k=0;k<6;k++)if(missing&(1<<k))if(j<0||s.radix[k]<s.radix[j])j=k;for(int x=0;x<s.radix[j]&&!timeout&&!memcap;x++)if(!forceword||x==trueword[j]){auto u=v;u.w[j]=x;u.mask|=1<<j;prefix(move(u));}return;}
   if(!s.permitted(c,site)||(v.q[c]>=0&&v.q[c]!=site))return;for(int d=0;d<s.N;d++)if(d!=c&&v.q[d]==site)return;v.q[c]=site;
  }
  if(beam.size()>=seedlimit){memcap=true;return;}mark(v);hash979(v);beam.push_back(move(v));seeds++;
 }
 // Exact existence check for a legal next letter, over every demanded lazy digit.
 bool exists(OState&v,int b,int t,int a){
  if(timeout||!tick())return false;load(v);int site;unsigned missing=s.backward(b,t,a,v.mask,site);
  if(missing){int j=-1;for(int k=0;k<6;k++)if(missing&(1<<k))if(j<0||s.radix[k]<s.radix[j])j=k;auto mask=v.mask;auto old=v.w[j];for(int x=0;x<s.radix[j]&&!timeout;x++)if(!forceword||x==trueword[j]){v.w[j]=x;v.mask=mask|(1<<j);if(exists(v,b,t,a)){v.mask=mask;v.w[j]=old;return true;}}v.mask=mask;v.w[j]=old;return false;}
  int c=s.ct[s.off[b]+t];if(!s.permitted(c,site)||(v.q[c]>=0&&v.q[c]!=site))return false;for(int d=0;d<s.N;d++)if(d!=c&&v.q[d]==site)return false;return true;
 }
 vector<int> letters(OState&v,int b){int t=v.head[b];vector<int>out;for(int a=0;a<s.A&&!timeout;a++)if(exists(v,b,t,a))out.push_back(a);return out;}
 int choose(OState&v,vector<int>&out){
  int named=-1;for(int b=0;b<s.B;b++)if(v.head[b]<s.len[b]&&rep[b][v.head[b]]==b&&v.q[s.ct[s.off[b]+v.head[b]]]>=0){named=b;break;}
  if(named>=0){if(fault==1){failed=true;return -2;}out=letters(v,named);return named;}
  int best=-1;size_t few=100;for(int b=0;b<s.B&&!timeout;b++)if(v.head[b]<s.len[b]&&rep[b][v.head[b]]==b){auto a=letters(v,b);if(a.size()<few){few=a.size();best=b;out=move(a);}if(few==0)break;}return best;
 }
 double childscore(const OState&v,int b,int a){int t=v.head[b],n=0;double score=v.score;for(int d=0;d<s.B;d++)if(t<s.len[d]&&rep[d][t]==b){score+=lp(v,d,t,a);n++;}return(score)/(v.placed+n);}
 void accept(OState u,int b,int t,int a){
  for(int d=0;d<s.B;d++)if(t<s.len[d]&&rep[d][t]==b){if(u.head[d]!=t){failed=true;return;}u.score+=lp(u,d,t,a);u.pt[s.off[d]+t]=a;u.head[d]++;u.placed++;}
  mark(u);hash979(u);auto&bucket=seen[u.h];for(int j:bucket)if(equal979(children[j],u)){dedup++;return;}bucket.push_back(children.size());children.push_back(move(u));if(children.size()>(size_t)width)full=true;
 }
 void legal(OState v,int b,int t,int a){
  if(full||timeout||failed||!tick())return;load(v);int site;unsigned missing=s.backward(b,t,a,v.mask,site);
  if(missing){int j=-1;for(int k=0;k<6;k++)if(missing&(1<<k))if(j<0||s.radix[k]<s.radix[j])j=k;for(int x=0;x<s.radix[j]&&!timeout&&!full;x++)if(!forceword||x==trueword[j]){auto u=v;u.w[j]=x;u.mask|=1<<j;legal(move(u),b,t,a);}return;}
  int c=s.ct[s.off[b]+t];if(!s.permitted(c,site)||(v.q[c]>=0&&v.q[c]!=site))return;for(int d=0;d<s.N;d++)if(d!=c&&v.q[d]==site)return;v.q[c]=site;accept(move(v),b,t,a);
 }
 void emitq(int c){while(c<s.N&&s.q[c]>=0)c++;if(c==s.N){emit(s.w,s.q,s.pt,s.total);leaves++;return;}for(int p=0;p<s.N;p++)if(s.occ[p]<0&&s.permitted(c,p)){s.q[c]=p;s.occ[p]=c;emitq(c+1);s.q[c]=-1;s.occ[p]=-1;}}
 void complete(OState v,int j){if(timeout||!tick())return;while(j<6&&(v.mask&(1<<j)))j++;if(j<6){for(int x=0;x<s.radix[j]&&!timeout;x++)if(!forceword||x==trueword[j]){auto u=v;u.w[j]=x;u.mask|=1<<j;complete(move(u),j+1);}return;}load(v);for(int k=0;k<s.N;k++)s.q[k]=v.q[k];fill(s.occ,s.occ+s.N,-1);for(int k=0;k<s.N;k++)if(s.q[k]>=0)s.occ[s.q[k]]=k;if(s.N<83)emitq(0);else if(s.complete_matching(0)){emit(s.w,s.q,s.pt,s.total);leaves++;}}
 struct Choice{double score;int parent;unsigned char b,a;};
 struct Worse{bool operator()(const Choice&a,const Choice&b)const{if(a.score!=b.score)return a.score<b.score;return pair<int,int>{a.parent,a.a}>pair<int,int>{b.parent,b.a};}};
 void run(){
  OState init;for(int b=0;b<s.B;b++){init.head[b]=s.plen[b];for(int t=0;t<s.plen[b];t++){int a=s.known[s.off[b]+t];init.score+=lp(init,b,t,a);init.pt[s.off[b]+t]=a;init.placed++;}}
  prefix(move(init));phase_complete=!timeout&&!memcap;if(!phase_complete)return;
  while(!beam.empty()&&!timeout&&!failed){
   bool done=true;for(auto&v:beam)if(v.placed<s.total){done=false;break;}if(done){for(auto&v:beam){complete(v,0);if(timeout)break;}return;}
   vector<Choice>choices;choices.reserve(beam.size()*s.A);int kbody=-1,kpos=-1,t_body=-1,t_pos=-1;bool knew=false,tnew=false;
   for(int p=0;p<(int)beam.size()&&!timeout&&!failed;p++){auto&v=beam[p];vector<int>as;int b=choose(v,as);if(b==-2)break;if(b<0){failed=true;break;}int t=v.head[b];if(v.truthkey&&kbody<0){kbody=b;kpos=t;knew=v.q[s.ct[s.off[b]+t]]<0;}if(v.truthtext&&t_body<0){t_body=b;t_pos=t;tnew=v.q[s.ct[s.off[b]+t]]<0;}for(int a:as)choices.push_back({childscore(v,b,a),p,(unsigned char)b,(unsigned char)a});}
   if(timeout||failed)return;sort(choices.begin(),choices.end(),[](const Choice&a,const Choice&b){return Worse()(b,a);});
   children.clear();seen.clear();full=false;
   for(auto c:choices){auto&v=beam[c.parent];legal(v,c.b,v.head[c.b],c.a);if(full||timeout||failed)break;}
   if(timeout||failed)return;waves++;peak=max(peak,(uint64_t)children.size());uint64_t k=0,t=0;for(size_t j=0;j<children.size();j++){if(!k&&children[j].truthkey)k=j+1;if(!t&&children[j].truthtext)t=j+1;}maxrank=max(maxrank,k);
   if(truth&&!ke&&(!k||k>(uint64_t)width)){ke=waves;kb=max(0,kbody);kp=max(0,kpos);kn=knew;kr=k?k:(full?width+1:0);}
   if(truth&&!te&&(!t||t>(uint64_t)width)){te=waves;tb=max(0,t_body);tp=max(0,t_pos);tn=tnew;tr=t?t:(full?width+1:0);}
   if(full){prunes++;children.resize(width);}beam=move(children);for(auto&v:beam)deepest=max(deepest,v.placed);
  }
 }
};
extern "C" void ordered979(int N,int A,int rule,int B,const int*l,const int*ct,const int*known,const int*allowed,int domain,int canonical,int width,double cap,uint64_t maxexp,const float*lm,const int*truth,const int*trueword,const int*trueq,int forceword,int fault,Emit emit,uint64_t*st){
 Ordered979 z;z.start=Clock::now();z.cap=cap;z.maxexp=maxexp;z.width=width;z.lm=lm;z.truth=truth;z.trueword=trueword;z.trueq=trueq;z.forceword=forceword;z.fault=fault;z.emit=emit;
 auto&s=z.s;s.N=N;s.A=A;s.rule=rule;s.B=B;s.ct=ct;s.known=known;s.allow=allowed;s.total=0;fill(s.bank,s.bank+N,-1);for(int a=0;a<A;a++)s.bank[N*a/A]=a;
 for(int a=0;a<min(A,14);a++)s.supports[0].push_back(N*a/A);for(int p=0;p<N&&s.supports[1].size()<13;p++)if(s.bank[p]<0)s.supports[1].push_back(p);for(auto&v:s.supports)for(int p:v)s.support[p]=true;
 for(int j=0;j<6;j++){int per=rule==1?12:rule==2?(j<3?3:4):rule==3?13:rule==4?16:domain;s.radix[j]=canonical?min(domain,per):domain;}
 bool possible=true;int longest=0;for(int b=0;b<B;b++){s.off[b]=s.total;s.len[b]=l[b];s.total+=l[b];longest=max(longest,l[b]);s.plen[b]=0;while(s.plen[b]<l[b]&&known[s.off[b]+s.plen[b]]>=0)s.plen[b]++;for(int t=s.plen[b];t<l[b];t++)if(known[s.off[b]+t]>=0)possible=false;}
 for(int b=0;b<B;b++)for(int t=0;t<l[b];t++){int r=b;for(int d=0;d<b;d++)if(t<l[d]&&equal(ct+s.off[b],ct+s.off[b]+t+1,ct+s.off[d])){r=d;break;}z.rep[b][t]=r;if(fault==2&&b==1&&t==0)z.rep[b][t]=0;if(z.rep[b][t]!=b&&!equal(ct+s.off[b],ct+s.off[b]+t+1,ct+s.off[z.rep[b][t]]))z.failed=true;}
 // Close known prefixes under the proved identical-ciphertext-prefix ties.
 // Caller supplies tie-closed cribs; check rather than silently dropping a crib.
 for(int b=0;b<B;b++)for(int t=0;t<s.plen[b];t++)for(int d=0;d<B;d++)if(t<l[d]&&z.rep[b][t]==z.rep[d][t])if(t>=s.plen[d]||known[s.off[b]+t]!=known[s.off[d]+t])possible=false;
 set<vector<int>>done;for(int t=0;t<longest;t++)for(int b=0;b<B;b++)if(t<s.plen[b]){vector<int>key(known+s.off[b],known+s.off[b]+t+1);key.push_back(ct[s.off[b]+t]);if(done.insert(key).second)z.cribev.push_back({b,t});}
 if(possible&&!z.failed)z.run();uint64_t out[]={z.expansions,z.waves,(uint64_t)z.leaves,(uint64_t)z.deepest,z.prunes,z.peak,(uint64_t)z.timeout,(uint64_t)(!z.prunes),z.ke,z.kb,z.kp,z.kn,z.kr,z.te,z.tb,z.tp,z.tn,z.tr,z.maxrank,(uint64_t)z.beam.size(),z.phaseA,z.seeds,(uint64_t)z.phase_complete,(uint64_t)z.memcap,(uint64_t)z.failed,sizeof(OState)};copy(out,out+26,st);
}
