#define M106_LIBRARY
// Exact finite-state puzzle clock. Chronological DFS, Hall matching, dead memo.
// One numerical thread. No language, corpus, or planted answer enters search.
#define main af_host_main
#include "pfx1209_afhost.cpp"
#undef main
#include <unordered_set>
#include <cstring>
#include "pfx1209_frozen.h"
struct Clock:Engine {
 int coreMode=0;int ladder=-1;array<vector<int>,9> skipCells;
 using T=chrono::steady_clock;
 struct Timer{double& x;T::time_point a;Timer(double&v):x(v),a(T::now()){}~Timer(){x+=chrono::duration<double>(T::now()-a).count();}};
 double propagateSeconds=0,earlySeconds=0,lateSeconds=0,hallSeconds=0,relaxSeconds=0;
 long hallCalls=0,hallReject=0,domainReject=0,propCalls=0;int deepest=0;
 array<long,1029> depthNodes{},depthDead{};
 bool match(const Dom& d,array<int,83>&q){Timer tm(hallSeconds);hallCalls++;bool ok=Engine::match(d,q);hallReject+=!ok;return ok;}
 void profile(ostream&out){out<<",\"profile\":{\"propagate_seconds\":"<<propagateSeconds<<",\"before24_seconds\":"<<earlySeconds<<",\"after24_seconds\":"<<lateSeconds<<",\"hall_seconds\":"<<hallSeconds<<",\"relax_seconds\":"<<relaxSeconds<<",\"hall_calls\":"<<hallCalls<<",\"hall_reject\":"<<hallReject<<",\"domain_reject\":"<<domainReject<<",\"prop_calls\":"<<propCalls<<",\"deepest_visited\":"<<deepest<<",\"nodes_by_depth\":";arrayjson(out,vector<long>(depthNodes.begin(),depthNodes.end()));out<<",\"dead_by_depth\":";arrayjson(out,vector<long>(depthDead.begin(),depthDead.end()));out<<'}';}


 struct Option{int v,o;Dom d;};
 vector<array<Bits,128>> maskLut,chartLut;
 array<Bits,24> quickMask{};array<bool,24> quickSeen{};
 array<array<Bits,24>,9> quickPost{};array<array<bool,24>,9> quickPostSeen{};
 array<unsigned char,12> chunks{};
 struct Req{int g;vector<pair<bool,int>> phases;};
 array<vector<Req>,9> frozenReq;
 int preparedP=-1,cachedP=-1,cachedK=-1,cachedN=-1;
 unordered_set<Bits,MaskHash> rejectedSets;
 long frozenTests=0,frozenReject=0,setCacheHits=0,frozenCandidates=0,frozenRemoved=0;
 double frozenSeconds=0;bool frozenEnabled=true;
 Answer deepestWitness;vector<int> deepestTau;
 void initFrozen(){
  // Suffix context must be invariant under every letter and every reset.
  for(int st=0;st<S;st++)for(int a=0;a<A;a++)if(context[late[st][a]]!=context[st]||context[reset[st]]!=context[st])frozenEnabled=false;
  if(!tauGiven)frozenEnabled=false;
  if(!frozenEnabled)return;
  maskLut.resize(400*12);chartLut.resize(9*12);
  for(int h=0;h<400;h++)for(int ch=0;ch<12;ch++)for(int v=1;v<128;v++){
   int x=ch*7+__builtin_ctz((unsigned)v);maskLut[h*12+ch][v]=maskLut[h*12+ch][v&(v-1)]|(x<83?Bits(1)<<ranks[h][x]:0);
  }
  for(int b=0;b<9;b++)for(int ch=0;ch<12;ch++)for(int v=1;v<128;v++){
   int x=ch*7+__builtin_ctz((unsigned)v);chartLut[b*12+ch][v]=chartLut[b*12+ch][v&(v-1)]|(x<83?Bits(1)<<charts[b][x]:0);
  }
 }
 Bits qmask(int j){
  if(!quickSeen[j]){Bits m=0;auto*p=&maskLut[(j+key.P*key.k)*12];for(int ch=0;ch<12;ch++)m|=p[ch][chunks[ch]];quickMask[j]=m;quickSeen[j]=true;}return quickMask[j];
 }
 Bits qpost(int b,int j){
  if(!quickPostSeen[b][j]){Bits x=qmask(j),m=0;auto*p=&chartLut[b*12];for(int ch=0;ch<12;ch++)m|=p[ch][(unsigned)(x>>(7*ch))&127];quickPost[b][j]=m;quickPostSeen[b][j]=true;}return quickPost[b][j];
 }
 void prepareFrozen(){
  for(auto&v:frozenReq)v.clear();
  for(int b=0;b<(int)ct.size();b++){
   array<vector<pair<bool,int>>,83> groups;
   for(int t=24;t<(int)ct[b].size();t++){
    if((coreMode&4)&&t<49)continue;
    if((coreMode&8)&&find(skipCells[b].begin(),skipCells[b].end(),t)!=skipCells[b].end())continue;
    pair<bool,int> q{t>=49,mod(t<49?t:t-align[b],key.P)};auto&v=groups[ct[b][t]];
    if(find(v.begin(),v.end(),q)==v.end())v.push_back(q);
   }
   for(int g=0;g<83;g++)if(!groups[g].empty())frozenReq[b].push_back({g,groups[g]});
   stable_sort(frozenReq[b].begin(),frozenReq[b].end(),[](const Req&a,const Req&b){return a.phases.size()>b.phases.size();});
  }
  preparedP=key.P;
 }
 vector<int>allShifts(){vector<int> v(key.P);iota(v.begin(),v.end(),0);return v;}
 bool frozenFilter(Dom& d){
  if(!frozenEnabled)return true;
  Timer timer(frozenSeconds);frozenTests++;
  if(maskLut.empty()){initFrozen();if(!frozenEnabled)return true;}
  int n=0;for(auto&r:ct)n+=r.size();
  if(preparedP!=key.P||cachedN!=n)prepareFrozen();
  if(cachedP!=key.P||cachedK!=key.k||cachedN!=n){rejectedSets.clear();cachedP=key.P;cachedK=key.k;cachedN=n;}
  Bits site=0;for(int a=0;a<A;a++)site|=Bits(1)<<sites[a];if(coreMode&(1|64))site=ALL83;
  if(rejectedSets.count(site)){setCacheHits++;return false;}
  for(int ch=0;ch<12;ch++)chunks[ch]=(unsigned)(site>>(7*ch))&127;
  quickSeen.fill(false);for(auto&v:quickPostSeen)v.fill(false);
  array<vector<Option>,9> options;
  vector<int> order;for(int b=0;b<(int)ct.size();b++)if(ct[b].size()>24)order.push_back(b);
  stable_sort(order.begin(),order.end(),[&](int a,int b){return offsets[a].size()<offsets[b].size()||(offsets[a].size()==offsets[b].size()&&ct[a].size()>ct[b].size());});
  auto fail=[&](){frozenReject++;rejectedSets.insert(site);return false;};
  for(int b:order){
   for(int v=0;v<C;v++)for(int o:((coreMode==256||coreMode==512||coreMode==1024)?allShifts():supplied?vector<int>{held.o[b]}:offsets[b])){
    Option opt{v,o,d};bool ok=true;
    for(const auto&q:frozenReq[b]){
     Bits m=opt.d[q.g];for(auto[post,j]:q.phases){int jj=mod(j+(post?o:0)+((post&&coreMode==1024)?0:steps[heldtau[v]]),key.P);Bits allow=0;if(((coreMode&16)||coreMode==128)&&post)allow=ALL83;else if(coreMode&32){for(int w=0;w<C;w++){int jw=mod(j+(post?o:0)+steps[heldtau[w]],key.P);allow|=post?qpost(b,jw):qmask(jw);}}else allow=post?qpost(b,jj):qmask(jj);m&=allow;if(!m)break;}
     if(!m){ok=false;break;}opt.d[q.g]=m;
    }
    if(ok){options[b].push_back(std::move(opt));frozenCandidates++;}
   }
   if(options[b].empty())return fail();
   // Union alternatives is a necessary naming domain. No v or offset is guessed.
   Dom any;any.fill(0);for(const auto&o:options[b])for(int g=0;g<83;g++)any[g]|=o.d[g];
   for(int g=0;g<83;g++){d[g]&=any[g];if(!d[g])return fail();}
  }
  for(int pass=0;pass<8;pass++){
   bool changed=false;
   // Identical24-glyph reset prefixes imply identical24-letter prefixes:
   // induction uses the same state/phase and injective letter-to-glyph map.
   // Therefore their frozen contexts agree under every legal key.
   array<unsigned,9> poss{};for(int b:order)for(auto&o:options[b])poss[b]|=1u<<o.v;
   for(int b:order)for(int j:order)if(!(coreMode&(2|4|32))&&b!=j&&ct[b].size()>=24&&ct[j].size()>=24&&equal(ct[b].begin(),ct[b].begin()+24,ct[j].begin()))poss[b]&=poss[j];
   for(int b:order){
    auto&opts=options[b];auto end=remove_if(opts.begin(),opts.end(),[&](const Option&o){if(!(poss[b]>>o.v&1))return true;for(int g=0;g<83;g++)if(!(d[g]&o.d[g]))return true;return false;});
    frozenRemoved+=opts.end()-end;changed|=end!=opts.end();opts.erase(end,opts.end());if(opts.empty())return fail();
    Dom any;any.fill(0);for(const auto&o:opts)for(int g=0;g<83;g++)any[g]|=o.d[g];
    for(int g=0;g<83;g++){Bits m=d[g]&any[g];if(!m)return fail();changed|=m!=d[g];d[g]=m;}
   }
   if(!changed)break;
  }
  array<int,83> q;if(!match(d,q))return fail();return true;
 }
 void recordPrefix(int idx,const Dom&d,const vector<int>&td){
  int old=0;for(auto&r:deepestWitness.pt)old+=r.size();if(idx<=old)return;
  Answer a;if(!match(d,a.q))return;a.status=1;a.key=key;a.pt=cut(ct,idx);
  for(int z=0;z<idx;z++){auto[b,t]=cells[z];a.pt[b][t]=letters[z];}
  deepestWitness=a;deepestTau.resize(C);for(int c=0;c<C;c++)deepestTau[c]=__builtin_ctz((unsigned)td[c]);
 }

 int A=27,S=3,C=3,r=3,initial=0;bool copyReset=true,tauGiven=false,enumerate=false,ignoreReset=false,ignoreState=false;
 vector<int> steps,reset,context,resets,heldtau,outtau;vector<vector<int>> early,late;
 vector<pair<int,int>> cells;vector<int> letters;vector<string> solutionSet;
 long branches=0,relaxed=0,memoHits=0;unordered_set<string> dead;static constexpr size_t MEMOMAX=30000;
 array<int,27> sites{};array<Bits,24> preM{};array<array<Bits,24>,9> postM{};array<array<int,27>,24> preT{};array<bool,24> preOK{};
 array<array<array<int,27>,24>,9> postT{};array<array<bool,24>,9> postOK{};
 array<Bits,24> unionPre{};array<bool,24> unionPreSeen{};array<array<Bits,24>,9> unionPost{};array<array<bool,24>,9> unionPostSeen{};
 void resetmaps(){for(int a=0;a<27;a++)sites[a]=(key.u*powers[key.e][a]+key.c)%83;preOK.fill(false);unionPreSeen.fill(false);for(auto& a:postOK)a.fill(false);for(auto& a:unionPostSeen)a.fill(false);}
 const array<int,27>& phaseTable(int b,bool post,int j){
  if(!preOK[j]){for(int a=0;a<27;a++)preT[j][a]=ranks[j+key.P*key.k][sites[a]];preM[j]=0;for(int a=0;a<A;a++)preM[j]|=Bits(1)<<preT[j][a];preOK[j]=true;}
  if(!post)return preT[j];
  if(!postOK[b][j]){for(int a=0;a<27;a++)postT[b][j][a]=charts[b][preT[j][a]];postM[b][j]=0;for(int a=0;a<A;a++)postM[b][j]|=Bits(1)<<postT[b][j][a];postOK[b][j]=true;}
  return postT[b][j];
 }
 const array<int,27>& at(int b,int t,int v){return phaseTable(b,t>=49,mod((t<49?t:t-align[b]+key.o[b])+steps[v],key.P));}
 bool resetting(int b,int t){return !ignoreReset&&(find(resets.begin(),resets.end(),t)!=resets.end()||(copyReset&&t==align[b]));}
 int before(int b,int t,int s){return ignoreState?initial:resetting(b,t)?reset[s]:s;}
 int next(int z,int s,int a){if(z+1==(int)cells.size()||cells[z+1].second==0)return initial;auto [b,t]=cells[z];int n=ignoreState?initial:(t<24?early:late)[s][a];return before(b,t+1,n);}
 int known(int b,int t){return b<(int)crib.size()&&t<(int)crib[b].size()?crib[b][t]:-1;}
 Bits unary(int b,int t){
  int cr=known(b,t);Bits m=0;int vs=t==0?1:(1<<r)-1;
  if(tauGiven&&t){vs=0;for(int c=0;c<C;c++)vs|=1<<heldtau[c];}
  for(int v=0;v<r;v++)if(vs>>v&1){int j=mod((t<49?t:t-align[b]+key.o[b])+steps[v],key.P);const auto& T=phaseTable(b,t>=49,j);if(cr>=0)m|=Bits(1)<<T[cr];else m|=t<49?preM[j]:postM[b][j];}
  return m;
 }
 bool relax(Dom& d,int b,int lo,int hi){Timer tm(relaxSeconds);for(int t=lo;t<hi;t++){d[ct[b][t]]&=unary(b,t);if(!d[ct[b][t]])return false;}return true;}
 bool singleton(Dom& d){Bits fixed=0;for(Bits x:d)if(pop(x)==1){if(fixed&x)return false;fixed|=x;}for(Bits& x:d)if(pop(x)>1){x&=~fixed;if(!x)return false;}return true;}
 // Exact local DFA arcs, relaxed reusable table values. Forgetting dependencies
 // between different future arcs loses pruning only. DFS enforces all of them.
 bool propagate(int idx,int state,Dom& d,vector<int>& td,vector<unsigned>& ad){
  Timer tm(propagateSeconds);Timer phase(cells[idx].second<24?earlySeconds:lateSeconds);propCalls++;
  unsigned AA=(1u<<A)-1;ad.assign(cells.size(),AA);vector<uint64_t> sd(cells.size(),(uint64_t(1)<<S)-1);
  for(int z=idx;z<(int)cells.size();z++){
   auto [b,t]=cells[z];int cr=known(b,t);if(cr>=0)ad[z]=1u<<cr;
   if(!t)sd[z]=uint64_t(1)<<initial;
   else if(resetting(b,t)){uint64_t m=0;for(int s=0;s<S;s++)m|=uint64_t(1)<<before(b,t,s);sd[z]=m;}
  }sd[idx]=uint64_t(1)<<state;
  for(int pass=0;pass<8;pass++){
   bool changed=false;if(!singleton(d))return false;
   for(int zz=0;zz<2;zz++)for(int q=idx;q<(int)cells.size();q++){
    int z=zz?((int)cells.size()-1-(q-idx)):q;auto [b,t]=cells[z];int glyph=ct[b][t];unsigned aaok=0;uint64_t sok=0,nok=0;Bits names=0;int onlyContext=-1,usedValues=0;
    for(uint64_t ss=sd[z];ss;ss&=ss-1){int s=__builtin_ctzll(ss),c=context[s],vs=t?td[c]:1;bool stateok=false;
     for(int v=0;v<r;v++)if(vs>>v&1){const auto& T=at(b,t,v);bool valueok=false;
      for(unsigned aa=ad[z];aa;aa&=aa-1){int a=__builtin_ctz(aa),x=T[a],ns=next(z,s,a);if(!((d[glyph]>>x)&1))continue;if(z+1<(int)cells.size()&&!((sd[z+1]>>ns)&1))continue;
       aaok|=1u<<a;names|=Bits(1)<<x;nok|=uint64_t(1)<<ns;stateok=valueok=true;
      }if(valueok)usedValues|=1<<v;
     }if(stateok){sok|=uint64_t(1)<<s;if(onlyContext==-1)onlyContext=c;else if(onlyContext!=c)onlyContext=-2;}
    }
    if(!aaok||!sok||!names){domainReject++;return false;}
    if(ad[z]!=aaok){ad[z]=aaok;changed=true;}if(sd[z]!=sok){sd[z]=sok;changed=true;}Bits dn=d[glyph]&names;if(!dn)return false;if(dn!=d[glyph]){d[glyph]=dn;changed=true;}
    if(z+1<(int)cells.size()){uint64_t ns=sd[z+1]&nok;if(!ns)return false;if(ns!=sd[z+1]){sd[z+1]=ns;changed=true;}}
    if(t&&onlyContext>=0){int v=td[onlyContext]&usedValues;if(!v)return false;if(v!=td[onlyContext]){td[onlyContext]=v;changed=true;}}
   }if(!changed)break;
  }array<int,83> q;return match(d,q);
 }
 string signature(int idx,int state,const Dom& d,const vector<int>& td){string s;s.resize(8+C+83*16);memcpy(s.data(),&idx,4);memcpy(s.data()+4,&state,4);for(int c=0;c<C;c++)s[8+c]=(char)td[c];memcpy(s.data()+8+C,d.data(),83*16);return s;}
 string solsignature(const Answer& out,const vector<int>& tau){ostringstream ss;ss<<key.c<<'|';for(int v:tau)ss<<v<<',';ss<<'|';for(int a:letters)ss<<a;ss<<'|';array<bool,83> seen{};for(auto [b,t]:cells)seen[ct[b][t]]=true;for(int g=0;g<83;g++)if(seen[g])ss<<g<<':'<<out.q[g]<<',';return ss.str();}
 bool dfs(int idx,int state,Dom d,vector<int> td,Answer& out){
  recordPrefix(idx,d,td);depthNodes[idx]++;deepest=max(deepest,idx);if((++branches&255)==0)check();
  if(idx==(int)cells.size()){
   if(!match(d,out.q))return false;out.status=1;out.key=key;out.pt=ct;for(int z=0;z<(int)cells.size();z++){auto [b,t]=cells[z];out.pt[b][t]=letters[z];}outtau.resize(C);for(int c=0;c<C;c++)outtau[c]=__builtin_ctz((unsigned)td[c]);
   if(enumerate){function<void(int)> collect=[&](int c){if(c==C){solutionSet.push_back(solsignature(out,outtau));return;}for(int v=0;v<r;v++)if(td[c]>>v&1){outtau[c]=v;collect(c+1);}};collect(0);out.status=0;return false;}return true;
  }
  vector<unsigned> ad;if(!propagate(idx,state,d,td,ad)){depthDead[idx]++;return false;}string sig=signature(idx,state,d,td);if(!enumerate&&dead.count(sig)){memoHits++;return false;}
  auto [b,t]=cells[idx];int g=ct[b][t],c=context[state],vs=t?td[c]:1;
  for(int v=0;v<r;v++)if(vs>>v&1){auto nt=td;if(t)nt[c]=1<<v;const auto& T=at(b,t,v);
   for(unsigned aa=ad[idx];aa;aa&=aa-1){int a=__builtin_ctz(aa),x=T[a];if(!((d[g]>>x)&1))continue;Dom dd=d;dd[g]=Bits(1)<<x;letters[idx]=a;if(dfs(idx+1,next(idx,state,a),dd,nt,out))return true;}
  }if(!enumerate&&dead.size()<MEMOMAX)dead.insert(move(sig));return false;
 }
 bool exact(Dom d,Answer& out){cells.clear();for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++)cells.emplace_back(b,t);letters.resize(cells.size());dead.clear();vector<int>td(C,(1<<r)-1);if(tauGiven)for(int c=0;c<C;c++)td[c]=1<<heldtau[c];return dfs(0,initial,d,td,out);}
 bool offsetsDFS(int b,Dom d,Answer& out){if((++nodes&127)==0)check();if(b==(int)ct.size())return exact(d,out);if(ct[b].size()<=49||offsets[b].size()==1)return offsetsDFS(b+1,d,out);for(int o:(supplied?vector<int>{held.o[b]}:offsets[b])){key.o[b]=o;Dom dd=d;array<int,83>q;if(relax(dd,b,49,ct[b].size())&&match(dd,q)&&offsetsDFS(b+1,dd,out))return true;}return false;}
 Answer trial(vector<vector<int>>data,vector<vector<int>>cr){ct=move(data);crib=move(cr);Answer out;Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;if(!frozenFilter(d))return out;for(int b=0;b<(int)ct.size();b++){if(!relax(d,b,0,min(49,(int)ct[b].size())))return out;if(offsets[b].size()==1||supplied){key.o[b]=supplied?held.o[b]:offsets[b][0];if(!relax(d,b,49,ct[b].size()))return out;}}array<int,83>q;if(!match(d,q))return out;relaxed++;offsetsDFS(0,d,out);return out;}
 Answer run(const vector<vector<int>>&data,const vector<vector<int>>&cr,bool frontier,int&best,Answer&witness,vector<int>&witTau){Answer result;nodes=globals=branches=relaxed=memoHits=0;rejectedSets.clear();cachedP=-1;preparedP=-1;int n=0;for(auto&r:data)n+=r.size();try{for(int P:(supplied?vector<int>{held.P}:periods))for(int k:(supplied?vector<int>{held.k}:ks))for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
   if((++globals&127)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;resetmaps();if(!frontier){auto a=trial(data,cr);if(a.status==1)return a;continue;}
   auto a=trial(cut(data,best+1),cut(cr,best+1));if(a.status!=1)continue;best++;witness=a;witTau=outtau;int lo=best,hi=n+1;while(hi-lo>1){int h=(lo+hi)/2;auto b=trial(cut(data,h),cut(cr,h));if(b.status==1){lo=h;best=h;witness=b;witTau=outtau;}else hi=h;}if(best==n)return witness;
  }}catch(runtime_error&){result.status=2;}return result;}
};
bool readclock(istream&in,Clock&en){in>>en.S>>en.C>>en.r>>en.initial>>en.copyReset;en.steps=readvec(in);en.reset=readvec(in);en.context=readvec(in);en.resets=readvec(in);en.early=readrows(in);en.late=readrows(in);return(bool)in;}
void cw(ostream&out,const Answer&a,const vector<int>&tau){witnessjson(out,a);out<<",\"tau\":";arrayjson(out,tau);}
#ifndef M106_LIBRARY
int main(int argc,char**argv){if(argc!=3)return 2;ifstream in(argv[1]);Clock en;double seconds;int fd;in>>seconds>>fd;readclock(in,en);en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)en.heldtau=readvec(in);if(!in||en.S>63||en.C>63)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));en.init();en.initFrozen();int best=0,n=0;for(auto&r:data)n+=r.size();Answer last;vector<int>wt;auto a=en.run(data,crib,fd==2,best,last,wt);long gl=en.globals,br=en.branches,no=en.nodes;bool exact=fd==2&&a.status==0;
 if(fd==1&&a.status==0){auto boundary=en.run(data,crib,true,best,last,wt);if(boundary.status==1)return 4;exact=boundary.status==0;}
 ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED")<<"\",\"complete\":"<<(a.status==2?"false":"true")<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"nodes\":"<<(en.nodes+(fd==1&&a.status==0?no:0))<<",\"branches\":"<<(en.branches+(fd==1&&a.status==0?br:0))<<",\"global_settings\":"<<(en.globals+(fd==1&&a.status==0?gl:0))<<",\"memo_hits\":"<<en.memoHits<<",\"solved_horizon\":"<<(a.status==1?n:best);
 if(a.status==1){out<<',';cw(out,a,en.outtau);}if(fd&&a.status!=1){out<<",\"first_death_bracket\":["<<best+1<<','<<n+1<<"],\"first_death_cell\":";if(exact)out<<best+1;else out<<"null";if(last.status==1){out<<",\"prefix_witness\":{";cw(out,last,wt);out<<'}';}}en.profile(out);out<<",\"frozen\":{\"seconds\":"<<en.frozenSeconds<<",\"tests\":"<<en.frozenTests<<",\"reject\":"<<en.frozenReject<<",\"cached_reject\":"<<en.setCacheHits<<",\"options\":"<<en.frozenCandidates<<",\"removed\":"<<en.frozenRemoved<<'}';if(en.deepestWitness.status==1){out<<",\"certified_prefix\":{";cw(out,en.deepestWitness,en.deepestTau);out<<'}';}out<<"}\n";return 0;}
#endif
