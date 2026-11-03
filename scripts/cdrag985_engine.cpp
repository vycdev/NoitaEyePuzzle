// Exact whole-word crib dragging for the Noita puzzle. No language pruning.
// Mechanical paths and canonical action periods are the pinned 972 engine.
#include "fnc972_engine.cpp"
#include <iostream>
#include <sstream>
#include <iomanip>
struct DState985 {
 array<unsigned char,1027> pt;
 array<signed char,83> q;
 array<unsigned char,6> w{};
 array<unsigned char,9> head{};
 unsigned char mask=0;
 DState985(){pt.fill(255);q.fill(-1);}
};
struct Trie985 {array<int,30> next;vector<int> order;bool terminal=false;Trie985(){next.fill(-1);}};
struct Drag985 {
 Search s;
 vector<int> lengths,ct,known,allowed,truth,tw,tq,fixedw;
 vector<vector<int>> prefixes;
 vector<Trie985> trie{Trie985()};
 vector<DState985> current,children;
 int target[9],rep[9][1027];
 uint64_t nodes=0,limit=200000000,frontcap=65536,hits=0,maxhits=16;
 uint64_t seeds=0,phase_nodes=0,words=0,letters=0,rejects=0,escape_entries=0,generated=0;
 uint64_t ranktext=0,rankkey=0,peak=0,levels=0,decode_calls=0;
 int maxescape=136,domain=0,canonical=1,fault=0;
 bool timeout=false,frontierstop=false,hitstop=false,failed=false,phase_done=false;
 bool escape_enabled=true,production=true;
 double cap=60; Clock::time_point start;
 bool stop()const{return timeout||frontierstop||hitstop||failed;}
 bool tick(){
  nodes++;
  if(nodes>limit||((nodes&255)==1&&chrono::duration<double>(Clock::now()-start).count()>=cap))timeout=true;
  return !stop();
 }
 void load(const DState985&v,int b=-1){
  for(int j=0;j<6;j++)s.w[j]=v.w[j];
  if(b<0){for(int j=0;j<s.total;j++)s.pt[j]=v.pt[j];}
  else for(int t=0;t<v.head[b];t++)s.pt[s.off[b]+t]=v.pt[s.off[b]+t];
 }
 int missing_digit(unsigned m){int j=-1;for(int k=0;k<6;k++)if(m&(1<<k))if(j<0||s.radix[k]<s.radix[j])j=k;return j;}
 template<class F> void bind(DState985 v,unsigned missing,F next){
  int j=missing_digit(missing);
  for(int x=0;x<s.radix[j]&&!stop();x++)if(fixedw[j]<0||x==fixedw[j]){
   auto u=v;u.w[j]=x;u.mask|=1<<j;next(move(u));
  }
 }
 bool force(DState985&v,int c,int p){
  if(!s.permitted(c,p)||(v.q[c]>=0&&v.q[c]!=p))return false;
  for(int d=0;d<s.N;d++)if(d!=c&&v.q[d]==p)return false;
  v.q[c]=p;return true;
 }
 bool istruth(const DState985&v,bool key){
  if(truth.empty())return false;
  for(int b=0;b<s.B;b++)for(int t=0;t<v.head[b];t++)if(v.pt[s.off[b]+t]!=truth[s.off[b]+t])return false;
  if(key){for(int j=0;j<6;j++)if((v.mask&(1<<j))&&v.w[j]!=tw[j])return false;
   for(int c=0;c<s.N;c++)if(v.q[c]>=0&&v.q[c]!=tq[c])return false;}
  return true;
 }
 void add(DState985 v,vector<DState985>&out){
  if(stop())return;generated++;
  if(!ranktext&&istruth(v,false))ranktext=out.size()+1;
  if(!rankkey&&istruth(v,true))rankkey=out.size()+1;
  // This is a stopping cap, never a beam: no retained child is discarded.
  if(out.size()>=frontcap){frontierstop=true;return;}
  out.push_back(move(v));peak=max(peak,(uint64_t)out.size());
 }
 void prefix(DState985 v){
  if(!tick())return;phase_nodes++;v.q.fill(-1);load(v);
  // Reusing the exact paths makes each demanded digit binding check all cribs.
  for(auto [b,t]:s.events){int site,a=s.known[s.off[b]+t],c=s.ct[s.off[b]+t];
   unsigned missing=s.backward(b,t,a,v.mask,site);
   if(missing){bind(move(v),missing,[&](DState985 u){prefix(move(u));});return;}
   if(!force(v,c,site)){rejects++;return;}
  }
  seeds++;add(move(v),current);
 }
 // One incremental exact letter extension, not a fresh solver invocation.
 template<class F> void letter(DState985 v,int b,int a,F next){
  if(!tick())return;letters++;int t=v.head[b],site;load(v,b);
  unsigned missing=s.backward(b,t,a,v.mask,site);
  if(missing){bind(move(v),missing,[&](DState985 u){letter(move(u),b,a,next);});return;}
  int c=s.ct[s.off[b]+t];if(!force(v,c,site)){rejects++;return;}
  for(int d=0;d<s.B;d++)if(t<target[d]&&rep[d][t]==b){
   if(v.head[d]!=t){failed=true;return;}v.pt[s.off[d]+t]=a;v.head[d]++;
  }
  next(move(v));
 }
 bool exists(DState985&v,int b,int a){
  if(!tick())return false;int t=v.head[b],site;load(v,b);
  unsigned missing=s.backward(b,t,a,v.mask,site);
  if(missing){int j=missing_digit(missing);auto oldw=v.w[j],oldmask=v.mask;
   for(int x=0;x<s.radix[j]&&!stop();x++)if(fixedw[j]<0||x==fixedw[j]){
    v.w[j]=x;v.mask=oldmask|(1<<j);if(exists(v,b,a)){v.w[j]=oldw;v.mask=oldmask;return true;}
   }v.w[j]=oldw;v.mask=oldmask;return false;
  }
  int c=s.ct[s.off[b]+t];if(!s.permitted(c,site)||(v.q[c]>=0&&v.q[c]!=site))return false;
  for(int d=0;d<s.N;d++)if(d!=c&&v.q[d]==site)return false;return true;
 }
 int choose(DState985&v){
  int best=-1,few=100;
  for(int b=0;b<s.B&&!stop();b++)if(v.head[b]<target[b]&&rep[b][v.head[b]]==b){
   int n=0;for(int a=0;a<s.A&&!stop();a++)if(exists(v,b,a))n++;
   if(n<few){few=n;best=b;}if(n==0)break;
  }
  return best;
 }
 // Trie nodes share letter work for dictionary words and preserve frequency order.
 void dictionary(DState985 v,int b,int node){
  if(!tick())return;
  if(v.head[b]>=target[b]){add(move(v),children);return;}
  if(trie[node].terminal)letter(v,b,s.A-1,[&](DState985 u){add(move(u),children);});
  for(int a:trie[node].order){if(stop())return;int child=trie[node].next[a];
   letter(v,b,a,[&](DState985 u){dictionary(move(u),b,child);});}
 }
 // A single logical wide escape has all non-dictionary strings as completions.
 // Strings are materialized lazily. The cap stops the entire census, not strings
 // selected by frequency. Empty/leading/repeated-space words are admitted.
 void escape(DState985 v,int b,int node,int length){
  if(!tick())return;
  if(v.head[b]>=target[b]){if(node<0)add(move(v),children);return;}
  if(node<0||!trie[node].terminal)letter(v,b,s.A-1,[&](DState985 u){add(move(u),children);});
  if(length>=maxescape)return;
  for(int a=0;a<s.A-1&&!stop();a++){
   int child=node<0?-1:trie[node].next[a];
   letter(v,b,a,[&](DState985 u){escape(move(u),b,child,length+1);});
  }
 }
 void expand(DState985 v,int b){
  words++;int t=v.head[b],at=t;while(at>0&&v.pt[s.off[b]+at-1]!=s.A-1)at--;
  int node=0;for(int j=at;j<t&&node>=0;j++)node=trie[node].next[v.pt[s.off[b]+j]];
  if(node>=0)dictionary(v,b,node);
  if(escape_enabled&&!stop()){escape_entries++;escape(move(v),b,node,t-at);}
 }
 void emit(DState985&v){
  vector<int> q(s.N),inv(s.N,-1),text(s.total);for(int c=0;c<s.N;c++){q[c]=v.q[c];if(q[c]>=0)inv[q[c]]=c;}
  for(int j=0;j<s.total;j++)text[j]=v.pt[j];
  function<void(int)> finishq=[&](int c){
   if(!tick())return;while(c<s.N&&q[c]>=0)c++;
   if(c<s.N){for(int p=0;p<s.N&&!stop();p++)if(inv[p]<0&&s.permitted(c,p)){
     q[c]=p;inv[p]=c;finishq(c+1);q[c]=-1;inv[p]=-1;if(s.N==83&&hits)return;}return;}
   cout<<"{\"hit\":true,\"word\":[";for(int j=0;j<6;j++)cout<<(j?",":"")<<int(v.w[j]);
   cout<<"],\"q\":[";for(int j=0;j<s.N;j++)cout<<(j?",":"")<<q[j];
   cout<<"],\"plaintext\":[";for(int b=0;b<s.B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.len[b];t++)cout<<(t?",":"")<<text[s.off[b]+t];cout<<"]";}cout<<"]}\n";
   hits++;if(maxhits&&hits>=maxhits)hitstop=true;
  };finishq(0);
 }
 // At S*, finish the physical decode using exact legal letters, not dictionary
 // assumptions on the remaining body. This stays in the same incremental core.
 void decode(DState985 v){
  if(!tick())return;decode_calls++;
  int b=choose(v);if(stop())return;
  if(b<0){
   if(v.mask!=63){bind(move(v),63&~v.mask,[&](DState985 u){decode(move(u));});return;}
   emit(v);return;
  }
  for(int a=0;a<s.A&&!stop();a++)letter(v,b,a,[&](DState985 u){decode(move(u));});
 }
 void growth(int level,uint64_t parents,bool complete,const vector<DState985>&out,const int*bodycounts=nullptr){
  cout<<"{\"growth\":true,\"level\":"<<level<<",\"parents\":"<<parents<<",\"frontier\":"<<out.size()<<",\"complete_level\":"<<(complete?"true":"false")<<",\"generated\":"<<generated<<",\"truth_text_rank\":"<<(ranktext?to_string(ranktext):"null")<<",\"truth_key_rank\":"<<(rankkey?to_string(rankkey):"null")<<",\"rank_censored\":"<<(!complete?"true":"false")<<",\"body_expansions\":[";
  for(int b=0;b<s.B;b++)cout<<(b?",":"")<<(bodycounts?bodycounts[b]:0);
  cout<<"],\"truth_heads\":[";bool first=true;
  for(auto&v:out)if(istruth(v,false)){for(int b=0;b<s.B;b++){cout<<(first?"":",")<<int(v.head[b]);first=false;}break;}
  cout<<"],\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<"}\n"<<flush;
 }
 void run(){
  start=Clock::now();DState985 init;
  for(int b=0;b<s.B;b++){init.head[b]=s.plen[b];for(int t=0;t<s.plen[b];t++)init.pt[s.off[b]+t]=s.known[s.off[b]+t];}
  prefix(move(init));phase_done=!stop();growth(0,1,phase_done,current);
  while(!current.empty()&&!stop()){
   children.clear();ranktext=rankkey=generated=0;uint64_t parents=current.size();int bodycounts[9]={};
   for(auto&v:current){if(stop())break;bool done=true;for(int b=0;b<s.B;b++)if(v.head[b]<target[b])done=false;
    if(done){int save[9];copy(target,target+9,save);for(int b=0;b<s.B;b++)target[b]=s.len[b];decode(v);copy(save,save+9,target);}
    else {auto u=v;int b=choose(u);if(b>=0&&!stop()){bodycounts[b]++;expand(move(u),b);}}
   }
   levels++;growth(levels,parents,!stop(),children,bodycounts);current=move(children);
  }
  cout<<"{\"summary\":true,\"status\":\""<<(failed?"FAILED_CONTROL":frontierstop?"FRONTIER_CAP":timeout?"TIME_CAP":hitstop?"HIT_CAP":hits?"LEGAL":"EMPTY")<<"\",\"exhaustive\":"<<(!stop()?"true":"false")<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"nodes\":"<<nodes<<",\"phase_nodes\":"<<phase_nodes<<",\"seeds\":"<<seeds<<",\"phase_complete\":"<<(phase_done?"true":"false")<<",\"levels\":"<<levels<<",\"peak\":"<<peak<<",\"word_expansions\":"<<words<<",\"letter_extensions\":"<<letters<<",\"escape_entries\":"<<escape_entries<<",\"rejects\":"<<rejects<<",\"decode_calls\":"<<decode_calls<<",\"hits\":"<<hits<<",\"state_bytes\":"<<sizeof(DState985)<<"}\n";
 }
};
int main(){
 ios::sync_with_stdio(false);cout<<setprecision(12);Drag985 z;auto&s=z.s;
 if(!(cin>>s.N>>s.A>>s.rule>>s.B>>z.domain>>z.canonical>>z.cap>>z.limit>>z.frontcap>>z.maxhits>>z.escape_enabled>>z.maxescape>>z.fault))return 1;
 z.lengths.resize(s.B);for(int&v:z.lengths)cin>>v;
 z.prefixes.resize(s.B);for(auto&v:z.prefixes){int n;cin>>n;v.resize(n);for(int&a:v)cin>>a;}
 for(int b=0;b<s.B;b++)cin>>z.target[b];s.total=accumulate(z.lengths.begin(),z.lengths.end(),0);
 z.ct.resize(s.total);for(int&v:z.ct)cin>>v;
 int have;cin>>have;if(have){z.allowed.resize(s.N*s.N);for(int&v:z.allowed)cin>>v;}
 z.fixedw.resize(6);for(int&v:z.fixedw)cin>>v;
 cin>>have;if(have){z.truth.resize(s.total);z.tw.resize(6);z.tq.resize(s.N);for(int&v:z.truth)cin>>v;for(int&v:z.tw)cin>>v;for(int&v:z.tq)cin>>v;}
 int nwords;cin>>nwords;for(int j=0;j<nwords;j++){int n,node=0;cin>>n;for(int k=0;k<n;k++){int a;cin>>a;if(z.trie[node].next[a]<0){int child=z.trie.size();z.trie[node].next[a]=child;z.trie[node].order.push_back(a);z.trie.push_back(Trie985());}node=z.trie[node].next[a];}z.trie[node].terminal=true;}
 z.known.assign(s.total,-1);s.known=z.known.data();s.ct=z.ct.data();s.allow=z.allowed.empty()?nullptr:z.allowed.data();
 fill(s.bank,s.bank+s.N,-1);for(int a=0;a<s.A;a++)s.bank[s.N*a/s.A]=a;
 for(int a=0;a<min(s.A,14);a++)s.supports[0].push_back(s.N*a/s.A);
 for(int p=0;p<s.N&&s.supports[1].size()<13;p++)if(s.bank[p]<0)s.supports[1].push_back(p);
 for(auto&v:s.supports)for(int p:v)s.support[p]=true;
 for(int j=0;j<6;j++){int per=s.rule==1?12:s.rule==2?(j<3?3:4):s.rule==3?13:s.rule==4?16:z.domain;s.radix[j]=z.canonical?min(z.domain,per):z.domain;}
 bool possible=true;int longest=0;
 for(int b=0;b<s.B;b++){s.off[b]=accumulate(z.lengths.begin(),z.lengths.begin()+b,0);s.len[b]=z.lengths[b];s.plen[b]=z.prefixes[b].size();copy(z.prefixes[b].begin(),z.prefixes[b].end(),z.known.begin()+s.off[b]);longest=max(longest,s.len[b]);
  for(int t=1;t<s.len[b];t++)if(s.ct[s.off[b]+t]==s.ct[s.off[b]+t-1])possible=false;
 }
 for(int b=0;b<s.B;b++)for(int t=0;t<s.len[b];t++){int r=b;for(int d=0;d<b;d++)if(t<s.len[d]&&equal(s.ct+s.off[b],s.ct+s.off[b]+t+1,s.ct+s.off[d])){r=d;break;}z.rep[b][t]=r;}
 for(int b=0;b<s.B;b++)for(int t=0;t<s.plen[b];t++)for(int d=0;d<s.B;d++)if(t<s.len[d]&&z.rep[b][t]==z.rep[d][t])if(t>=s.plen[d]||s.known[s.off[b]+t]!=s.known[s.off[d]+t])possible=false;
 set<vector<int>>done;
 for(int t=0;t<longest;t++)for(int b=0;b<s.B;b++)if(t<s.plen[b]){vector<int>key(s.known+s.off[b],s.known+s.off[b]+t+1);key.push_back(s.ct[s.off[b]+t]);if(done.insert(key).second)s.events.push_back({b,t});}
 if(z.fault==1&&z.allowed.size()){int c=s.ct[0];for(int p=0;p<s.N;p++)z.allowed[c*s.N+p]=0;}
 if(z.fault==2&&s.B>1)z.prefixes[1][0]=(z.prefixes[1][0]+1)%s.A,z.known[s.off[1]]=z.prefixes[1][0];
 if(z.fault==3&&s.total>1)z.ct.back()=z.ct[z.ct.size()-2];
 if(!possible){z.start=Clock::now();cout<<"{\"summary\":true,\"status\":\"EMPTY\",\"exhaustive\":true,\"seconds\":0,\"hits\":0,\"precheck_empty\":true}\n";return 0;}
 z.run();return z.failed?9:0;
}
