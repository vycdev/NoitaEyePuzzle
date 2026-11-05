// Incremental opening growth for the Noita card puzzle; no evaluator input.
#define main prior_search_main
#include "rt1023_engine.cpp"
#undef main
#include <unordered_map>
#include <memory>
#include <iomanip>
#include "gp1040_prior.hpp"
gp1040::Prior gpPrior;bool gpNew=false,gpWord=false;std::string gpPath;std::unordered_map<std::string,std::array<double,32>> gpCache;
constexpr int DEPTH2=40;
struct GS {State s;uint8_t letters[MM][DEPTH2];bool visited[MM];};
struct Ev {int pos;vector<int> bodies;};
struct Node {string code;array<array<uint8_t,DEPTH2>,MM> text{};vector<uint16_t> words;vector<uint8_t> bindings;bool fast=true;double score=0;};
struct WS {uint16_t word;GS state;};
using Pack=vector<WS>;
vector<array<array<uint8_t,NN>,NN>> tables;
vector<Ev> events2;
bool faultDrop=false,faultStale=false,faultReset=false,fullWords=false,capped2=false;
uint64_t traceHits=0,traceMisses=0,fastChecks=0;
uint64_t rebuilt=0,extended=0,closureCalls=0,moves2=0,cacheHits=0,cacheMiss=0,cacheEvictions=0,skipRank=0,epoch=0,tick2=0;
struct Cache {shared_ptr<Pack> pack;uint64_t touched;};
unordered_map<string,Cache> stateCache;
unordered_map<string,vector<uint16_t>> resultCache;
size_t cacheBytes=0;const size_t CACHE_LIMIT=64*1024*1024;
string key2(const string&code){return to_string(faultStale?0:epoch)+":"+code;}
bool expired2(){if(elapsed()>=cap){capped2=true;return true;}return false;}
void beginBody(GS&t,int j){
 if(t.visited[j])return;t.visited[j]=true;
 if(faultReset&&j+1<M)copy(t.s.deck[j+1],t.s.deck[j+1]+N,t.s.deck[j]);
}
void advance2(GS&t,int j,int a,int word){
 beginBody(t,j);int p=t.s.pos[j];if(p<DEPTH2)t.letters[j][p]=a;
 uint8_t tmp[NN];const auto&action=tables[word][a];for(int site=0;site<N;site++)tmp[site]=t.s.deck[j][action[site]];
 copy(tmp,tmp+N,t.s.deck[j]);t.s.pos[j]++;moves2++;
}
bool closure2(GS&t,int word){
 closureCalls++;bool change=true;while(change){change=false;
  for(int j=M-1;j>=0;j--)while(t.s.pos[j]<lens[j]){
   int p=t.s.pos[j],g=ct[j][p],a=-1;
   if(p>=plen[j]&&t.s.q[g]<0)break;beginBody(t,j);
   if(p<plen[j]){a=cr[j][p];if(!place(t.s,g,t.s.deck[j][rd[a]]))return false;}
   else if(t.s.q[g]>=0){for(int b=0;b<A;b++)if(t.s.deck[j][rd[b]]==t.s.q[g]){a=b;break;}if(a<0)return false;}
   else break;
   advance2(t,j,a,word);change=true;
  }
 }return true;
}
vector<Ev> schedule2(int depth){
 vector<Ev> ev;for(int p=0;p<depth;p++){
  vector<vector<int>> groups;
  for(int b=0;b<M;b++){int g=-1;for(int i=0;i<(int)groups.size();i++){
   int j=groups[i][0];if(equal(ct[b].begin(),ct[b].begin()+p+1,ct[j].begin())){g=i;break;}}
   if(g<0)groups.push_back({b});else groups[g].push_back(b);}
  for(auto&v:groups)ev.push_back({p,v});
 }return ev;
}
void setupCr(const Node&p){
 fill(plen,plen+M,0);for(int i=0;i<(int)p.code.size();i++)for(int j:events2[i].bodies)plen[j]++;
 for(int j=0;j<M;j++){cr[j].resize(plen[j]);for(int i=0;i<plen[j];i++)cr[j][i]=p.text[j][i];}
}
void cache2(const Node&p,shared_ptr<Pack> pack){
 auto key=key2(p.code);size_t bytes=pack->size()*sizeof(WS);if(bytes>CACHE_LIMIT)return;
 auto old=stateCache.find(key);if(old!=stateCache.end()){cacheBytes-=old->second.pack->size()*sizeof(WS);stateCache.erase(old);}
 while(cacheBytes+bytes>CACHE_LIMIT&&!stateCache.empty()){
  auto victim=min_element(stateCache.begin(),stateCache.end(),[](const auto&a,const auto&b){return a.second.touched<b.second.touched;});
  cacheBytes-=victim->second.pack->size()*sizeof(WS);stateCache.erase(victim);cacheEvictions++;
 }
 stateCache[key]={pack,++tick2};cacheBytes+=bytes;
}
// A single body's physical deck depends only on its own letters and keyword.
// These exact traces are shared across every node/body with that group prefix.
// Naming constraints remain global and are merged before full-message closure.
struct BodyTrace {array<uint8_t,NN> deck{};array<uint8_t,DEPTH2> origin{};};
struct TraceSlot {uint64_t hash=0;uint16_t word=0;uint8_t length=0;array<uint8_t,DEPTH2> letters{};BodyTrace trace;};
vector<BodyTrace> shortTraces;vector<uint8_t> shortValid;vector<TraceSlot> traceSlots;int shortStride;
BodyTrace bodyTrace(int word,const string&letters){
 size_t len=letters.size();int index=0;
 if(len==1)index=1+letters[0]-97;
 else if(len==2)index=1+A+(letters[0]-97)*A+letters[1]-97;
 size_t shortId=size_t(word)*shortStride+index;
 if(len<=2&&shortValid[shortId]){traceHits++;return shortTraces[shortId];}
 uint64_t h=(1469598103934665603ULL^uint64_t(word+1))*1099511628211ULL;for(unsigned char c:letters)h=(h^c)*1099511628211ULL;h|=1;
 auto&slot=traceSlots[h&(traceSlots.size()-1)];
 if(len>2&&slot.hash==h&&slot.word==word&&slot.length==len&&equal(letters.begin(),letters.end(),slot.letters.begin())){traceHits++;return slot.trace;}traceMisses++;
 BodyTrace out;
 if(letters.empty())iota(out.deck.begin(),out.deck.end(),0);
 else{auto parent=bodyTrace(word,letters.substr(0,len-1));int a=letters.back()-97;out.origin=parent.origin;out.origin[len-1]=parent.deck[rd[a]];
 for(int i=0;i<N;i++)out.deck[i]=parent.deck[tables[word][a][i]];}
 if(len<=2){shortTraces[shortId]=out;shortValid[shortId]=1;}else{slot.hash=h;slot.word=word;slot.length=len;copy(letters.begin(),letters.end(),slot.letters.begin());slot.trace=out;}return out;
}
vector<pair<string,vector<int>>> bodyGroups;
void groups2(){
 bodyGroups.clear();for(int j=0;j<M;j++){string text;for(int a:cr[j])text+=char(97+a);int found=-1;
 for(int i=0;i<int(bodyGroups.size());i++)if(bodyGroups[i].first==text){found=i;break;}
 if(found<0)bodyGroups.push_back({text,{j}});else bodyGroups[found].second.push_back(j);}
}
bool fromTraces(GS&t,int word){
 fill(t.s.q,t.s.q+N,-1);fill(t.s.inv,t.s.inv+N,-1);
 if(faultReset){
  array<uint8_t,NN> deck;iota(deck.begin(),deck.end(),0);
  for(int j=M-1;j>=0;j--){for(int p=0;p<plen[j];p++){int a=cr[j][p];if(!place(t.s,ct[j][p],deck[rd[a]]))return false;t.letters[j][p]=a;auto old=deck;for(int i=0;i<N;i++)deck[i]=old[tables[word][a][i]];}
   copy(deck.begin(),deck.begin()+N,t.s.deck[j]);t.s.pos[j]=plen[j];t.visited[j]=true;}
  return closure2(t,word);
 }
 for(const auto&g:bodyGroups){auto trace=bodyTrace(word,g.first);
 for(int j:g.second){for(int i=0;i<plen[j];i++){if(!place(t.s,ct[j][i],trace.origin[i]))return false;t.letters[j][i]=cr[j][i];}
 copy(trace.deck.begin(),trace.deck.begin()+N,t.s.deck[j]);t.s.pos[j]=plen[j];t.visited[j]=plen[j]>0;}}
 return closure2(t,word);
}
struct WavePlan {vector<int> glyphs;array<int,MM> lengths{};bool noForced=false;};
vector<WavePlan> wavePlan;
void plans2(){
 wavePlan.assign(events2.size()+1,{});wavePlan[0].noForced=true;
 for(size_t z=0;z<events2.size();z++){auto p=wavePlan[z];auto e=events2[z];int glyph=ct[e.bodies[0]][e.pos];
 if(find(p.glyphs.begin(),p.glyphs.end(),glyph)==p.glyphs.end())p.glyphs.push_back(glyph);
 for(int j:e.bodies)p.lengths[j]++;
 p.noForced=true;for(int j=0;j<M;j++)if(p.lengths[j]<lens[j]&&find(p.glyphs.begin(),p.glyphs.end(),ct[j][p.lengths[j]])!=p.glyphs.end())p.noForced=false;
 wavePlan[z+1]=std::move(p);}
}
void beamChild2(const Node&p,Node&child){
 size_t step=p.code.size();auto e=events2[step];auto&before=wavePlan[step];auto&after=wavePlan[step+1];
 if(p.fast&&after.noForced&&!faultReset){
  // An exact fast case: every next ciphertext label is unbound, so the full
  // fixed point has no additional moves. Only the newly supplied binding changes.
  int glyph=ct[e.bodies[0]][e.pos],K=before.glyphs.size(),known=find(before.glyphs.begin(),before.glyphs.end(),glyph)-before.glyphs.begin();
  string text;int j=e.bodies[0];for(int z=0;z<e.pos;z++)text+=char(97+p.text[j][z]);int a=child.code.back()-97;
  child.fast=true;child.bindings.reserve(p.words.size()*after.glyphs.size());
  int shortIndex=text.empty()?0:text.size()==1?1+text[0]-97:1+A+(text[0]-97)*A+text[1]-97;
  for(size_t wi=0;wi<p.words.size();wi++){
   if((extended++&1023)==0&&expired2())return;int word=p.words[wi];uint8_t origin;
   if(text.size()<=2){size_t id=size_t(word)*shortStride+shortIndex;if(!shortValid[id])bodyTrace(word,text);else traceHits++;origin=shortTraces[id].deck[rd[a]];}
   else{auto trace=bodyTrace(word,text);origin=trace.deck[rd[a]];}
   const uint8_t*row=K?p.bindings.data()+wi*K:nullptr;bool ok=true;
   if(known<K)ok=row[known]==origin;else for(int g=0;g<K;g++)if(row[g]==origin){ok=false;break;}
   fastChecks++;if(ok){child.words.push_back(word);for(int g=0;g<K;g++)child.bindings.push_back(row[g]);if(known==K)child.bindings.push_back(origin);}
  }
 }else{
  child.fast=false;setupCr(child);groups2();for(int w:p.words){if((extended++&255)==0&&expired2())return;GS state;if(fromTraces(state,w))child.words.push_back(w);}
 }
 if(faultDrop&&!child.words.empty()){child.words.erase(child.words.begin());if(child.fast)child.bindings.erase(child.bindings.begin(),child.bindings.begin()+after.glyphs.size());}
}
shared_ptr<Pack> states2(const Node&p){
 auto it=stateCache.find(key2(p.code));if(it!=stateCache.end()){cacheHits++;it->second.touched=++tick2;return it->second.pack;}
 cacheMiss++;setupCr(p);groups2();auto pack=make_shared<Pack>();pack->reserve(p.words.size());
 for(int w:p.words){if((rebuilt++&127)==0&&expired2())return {};WS ws{};ws.word=w;if(!fromTraces(ws.state,w)){cerr<<"parent keyword disappeared\n";exit(11);}pack->push_back(ws);}
 cache2(p,pack);return pack;
}
double gpOldScore(const Node&p,const Ev&e,int a){
 double v=p.score;for(int j:e.bodies){int n=min(5,e.pos+1);size_t index=0;for(int k=e.pos-n+1;k<e.pos;k++)index=index*A+p.text[j][k];index=index*A+a;
  v+=lm.empty()?-log(double(A)):lm[offsets[n]+index];}return v;
}
double score2(const Node&p,const Ev&e,int a){
 if(!gpNew)return gpOldScore(p,e,a);
 double v=p.score;for(int j:e.bodies){std::string prefix;for(int k=0;k<e.pos;k++)prefix+=char(97+p.text[j][k]);
 auto it=gpCache.find(prefix);if(it==gpCache.end()){if(gpCache.size()>100000)gpCache.clear();it=gpCache.emplace(prefix,gpPrior.distribution(prefix,gpWord)).first;}
 v+=std::log(it->second[a]);}return v;
}
Node childNode(const Node&p,int letter){auto e=events2[p.code.size()];Node c;c.code=p.code+char(97+letter);c.text=p.text;for(int j:e.bodies)c.text[j][e.pos]=letter;c.score=score2(p,e,letter);return c;}
shared_ptr<Pack> extend2(const Node&p,Node&child,shared_ptr<Pack> parent={}){
 if(!parent)parent=states2(p);if(!parent)return {};setupCr(child);auto e=events2[p.code.size()];int a=child.code.back()-97;
 auto out=make_shared<Pack>();out->reserve(parent->size());
 for(const auto&ws:*parent){
  if((extended++&255)==0&&expired2())return {};GS state=ws.state;bool ok=true;
  for(int j:e.bodies){beginBody(state,j);if(state.s.pos[j]>e.pos){if(state.letters[j][e.pos]!=a){ok=false;break;}}
   else if(state.s.pos[j]==e.pos){if(!place(state.s,ct[j][e.pos],state.s.deck[j][rd[a]])){ok=false;break;}advance2(state,j,a,ws.word);}else{cerr<<"prefix gap\n";exit(12);}}
  if(ok&&closure2(state,ws.word)){child.words.push_back(ws.word);out->push_back({ws.word,state});}
 }
 if(faultDrop&&!child.words.empty()){child.words.erase(child.words.begin());out->erase(out->begin());}
 // Tiny/deep survivor sets are cheap to retain; large early sets are reconstructed
 // only once per needed parent and cached with a strict64MiB state limit.
 if(out->size()<=32)cache2(child,out);
 return out;
}
void words2(const vector<uint16_t>&words){cout<<'[';for(size_t i=0;i<words.size();i++)cout<<(i?",":"")<<words[i];cout<<']';}
void frontier2(int step,const vector<Node>&front,size_t tested,size_t pending){
 auto e=events2[step];int lengths[MM]{};for(int z=0;z<=step;z++)for(int j:events2[z].bodies)lengths[j]++;
 cout<<"{\"type\":\"frontier\",\"step\":"<<step<<",\"position\":"<<e.pos<<",\"bodies\":[";for(size_t i=0;i<e.bodies.size();i++)cout<<(i?",":"")<<e.bodies[i];
 cout<<"],\"complete_depth\":"<<*min_element(lengths,lengths+M)<<",\"retained\":"<<front.size()<<",\"tested_candidates\":"<<tested<<",\"rank_bounded_unexamined\":"<<pending<<",\"seconds\":"<<elapsed()<<",\"prefixes\":[";
 for(size_t i=0;i<front.size();i++){if(i)cout<<',';cout<<"[\""<<front[i].code<<"\","<<setprecision(15)<<front[i].score<<','<<front[i].words.size();if(fullWords){cout<<',';words2(front[i].words);}else cout<<','<<front[i].words.front();cout<<']';}cout<<"]}\n"<<flush;
}
struct Option {int parent,letter;double score;};
void beam2(int width,int maxWaves){
 Node root;for(int w=0;w<A*A;w++)root.words.push_back(w);vector<Node> front{root};int steps=0;bool trimmed=false;
 for(int z=0;z<min(maxWaves,(int)events2.size());z++){
  auto e=events2[z];vector<Option> opts;opts.reserve(front.size()*A);
  for(size_t i=0;i<front.size();i++)for(int a=0;a<A;a++)opts.push_back({int(i),a,score2(front[i],e,a)});
  sort(opts.begin(),opts.end(),[&](const Option&a,const Option&b){if(a.score!=b.score)return a.score>b.score;const auto&ac=front[a.parent].code;const auto&bc=front[b.parent].code;if(ac!=bc)return ac<bc;return a.letter<b.letter;});
  vector<Node> next;size_t examined=0;
  for(auto op:opts){if(expired2())break;Node child=childNode(front[op.parent],op.letter);beamChild2(front[op.parent],child);if(capped2)break;examined++;
   if(!child.words.empty())next.push_back(std::move(child));if(next.size()==size_t(width))break;}
  if(capped2)break;size_t pending=opts.size()-examined;skipRank+=pending;trimmed|=pending>0;front=std::move(next);steps=z+1;frontier2(z,front,examined,pending);if(front.empty())break;
 }
 int lengths[MM]{};for(int z=0;z<steps;z++)for(int j:events2[z].bodies)lengths[j]++;
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped2?"CAPPED":front.empty()?"EMPTY":"FRONTIER")<<"\",\"keys\":0,\"steps\":"<<steps<<",\"complete_depth\":"<<*min_element(lengths,lengths+M)<<",\"retained\":"<<front.size()<<",\"trimmed\":"<<(trimmed?"true":"false");
}
uint64_t visits2=0;int maxDepth2=0,completedBand2=-1,activeBand2=0;vector<Node> leaves2;
void ldsVisit2(const Node&p,int band,shared_ptr<Pack> state){
 if(capped2||expired2())return;visits2++;int step=p.code.size();maxDepth2=max(maxDepth2,step);
 cout<<"{\"type\":\"visit\",\"band\":"<<activeBand2<<",\"remaining\":"<<band<<",\"code\":\""<<p.code<<"\",\"score\":"<<setprecision(15)<<p.score<<",\"words\":"<<p.words.size()<<",\"first_word\":"<<p.words.front();if(fullWords){cout<<",\"legal_words\":";words2(p.words);}cout<<"}\n";
 if(step==(int)events2.size()){if(band==0)leaves2.push_back(p);return;}
 vector<int> order(A);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){double x=score2(p,events2[step],a),y=score2(p,events2[step],b);return x==y?a<b:x>y;});
 for(int rank=0;rank<A&&!capped2;rank++){int cost=rank!=0;if(cost>band)continue;Node child=childNode(p,order[rank]);auto next=extend2(p,child,state);if(!next)return;if(!child.words.empty())ldsVisit2(child,band-cost,next);}
}
void lds2(){
 Node root;for(int w=0;w<A*A;w++)root.words.push_back(w);auto pack=states2(root);
 for(int band=0;band<=int(events2.size())&&!capped2;band++){activeBand2=band;ldsVisit2(root,band,pack);if(!capped2)completedBand2=band;}
 for(const auto&p:leaves2)cout<<"{\"type\":\"leaf\",\"code\":\""<<p.code<<"\",\"words\":"<<p.words.size()<<",\"score\":"<<p.score<<"}\n";
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped2?"CAPPED":leaves2.empty()?"EMPTY":"FRONTIER")<<"\",\"keys\":0,\"visits\":"<<visits2<<",\"max_events\":"<<maxDepth2<<",\"retained\":"<<leaves2.size()<<",\"completed_band\":"<<completedBand2<<",\"active_band\":"<<activeBand2;
}
int main(int argc,char**argv){
 int maxWaves=100000;for(int i=2;i<argc;i++){string v=argv[i];if(v=="--words")fullWords=true;else if(v=="--drop")faultDrop=true;else if(v=="--stale")faultStale=true;else if(v=="--reset")faultReset=true;else if(v=="--waves"&&i+1<argc)maxWaves=stoi(argv[++i]);else if(v=="--prior"&&i+1<argc){gpPath=argv[++i];gpNew=true;}else if(v=="--word")gpWord=true;}
 if(gpNew)gpPrior.load(gpPath);
 while(true){
  gpCache.clear();
  int width,depth,kind;if(!(cin>>N>>A>>M>>cap>>width>>depth>>kind))break;began=Clock::now();epoch++;capped2=false;rebuilt=extended=closureCalls=moves2=cacheHits=cacheMiss=cacheEvictions=skipRank=0;traceHits=traceMisses=fastChecks=0;visits2=0;maxDepth2=0;completedBand2=-1;leaves2.clear();
  if(!faultStale){stateCache.clear();resultCache.clear();cacheBytes=0;}
  if(N>NN||A*2>N||M>MM||depth>DEPTH2)return 3;fill(fixedQ,fixedQ+N,-1);
  for(int j=0;j<M;j++){cin>>lens[j]>>plen[j];ct[j].resize(lens[j]);cr[j].resize(plen[j]);for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;}
  if(!cin)return 4;for(int a=0;a<A;a++)rd[a]=(N==83&&A==27)?3*a:N*a/A;
  powers[0]=1;size_t size=0;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=size;size+=powers[n];}lm.clear();
  if(argc>1&&string(argv[1])!="-"){ifstream f(argv[1],ios::binary);lm.resize(size);f.read((char*)lm.data(),size*sizeof(float));if(!f)return 5;}
  tables.resize(A*A);for(int x=0;x<A;x++)for(int k=0;k<A;k++){xword=x;kword=k;makeActions();copy(&act[0][0],&act[0][0]+NN*NN,&tables[x*A+k][0][0]);}
  shortStride=1+A+A*A;shortTraces.resize(size_t(A*A)*shortStride);shortValid.assign(shortTraces.size(),0);traceSlots.clear();traceSlots.resize(1<<18);events2=schedule2(depth);plans2();
  if(kind==3||kind==2){
   vector<string> queries;if(kind==3){int count;cin>>count;while(count--){string s;cin>>s;queries.push_back(s=="-"?"":s);}}
   else{for(int length=0;length<=depth;length++){string code;for(auto e:events2)if(e.pos<length)code+=char(97+cr[e.bodies[0]][e.pos]);queries.push_back(code);}}
   for(size_t qi=0;qi<queries.size();qi++){
    Node p;for(int w=0;w<A*A;w++)p.words.push_back(w);auto state=states2(p);
    for(char c:queries[qi]){Node child=childNode(p,c-97);auto next=extend2(p,child,state);p=std::move(child);state=next;if(!state)return 17;}
    string k=key2(queries[qi]);auto found=resultCache.find(k);if(found!=resultCache.end()){p.words=found->second;cacheHits++;}else resultCache[k]=p.words;
    cout<<"{\"type\":\"query\",\"query\":"<<qi<<",\"code\":\""<<queries[qi]<<"\",\"legal_words\":";words2(p.words);cout<<"}\n";
   }
   cout<<"{\"type\":\"summary\",\"status\":\"COMPLETE\",\"keys\":0,\"queries\":"<<queries.size();
  }else if(kind==0)beam2(width,maxWaves);else if(kind==4)lds2();else return 7;
  cout<<",\"rebuild_tests\":"<<rebuilt<<",\"extension_tests\":"<<extended<<",\"closure_calls\":"<<closureCalls<<",\"moves\":"<<moves2<<",\"cache_hits\":"<<cacheHits<<",\"cache_misses\":"<<cacheMiss<<",\"cache_evictions\":"<<cacheEvictions<<",\"rank_bounded_unexamined\":"<<skipRank<<",\"state_cache_bytes\":"<<cacheBytes<<",\"body_trace_hits\":"<<traceHits<<",\"fast_keyword_checks\":"<<fastChecks<<",\"body_trace_misses\":"<<traceMisses<<",\"body_traces\":"<<shortTraces.size()+traceSlots.size()<<",\"seconds\":"<<elapsed()<<"}\n"<<flush;
 }
 return 0;
}
