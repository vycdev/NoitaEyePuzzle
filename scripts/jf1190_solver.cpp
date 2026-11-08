// Exact naming-hidden puzzle decoder. Lazy reusable context values plus Hall.
// Future-context relaxation drops dependencies only; chronological DFS is exact.
#define main af_host_main
#include "jf1190_afhost.cpp"
#undef main
#include <unordered_set>
#include <cstring>
struct Joint:Engine{
 int kind=0,r=2,A=27,tiny=0;bool enumerate=false; vector<string> solutions;
 vector<vector<int>> reference;int minDiff=0;
 array<array<int,27>,27> contextId{};
 vector<pair<int,int>> contexts;vector<int> heldtau,outtau;bool tauGiven=false;
 vector<pair<int,int>> cells,knownState;vector<int> letters;unordered_set<string> dead;
 long branches=0,hits=0;array<int,27> sites{};
 array<Bits,24> preMask{},preUnion{};array<bool,24> unionSeen{};array<array<Bits,24>,9> postMask{},postUnion{};array<array<bool,24>,9> punionSeen{};
 array<array<int,27>,24> preT{};array<array<array<int,27>,24>,9> postT{};array<bool,24> seen{};array<array<bool,24>,9> pseen{};
 pair<int,int> initial(){return {-1,kind==3||kind==4?0:-1};}
 pair<int,int> reset(pair<int,int>s,int t){if(kind==1&&(t==28||t==36))return initial();return s;}
 void init(){Engine::init();for(auto&row:contextId)row.fill(-1);for(int i=0;i<(int)contexts.size();i++)contextId[contexts[i].first][contexts[i].second]=i;}
 int index(pair<int,int>s){return s.first<0||s.first>=27||s.second<0||s.second>=27?-1:contextId[s.first][s.second];}
 int vowel(int a){int vv[]={0,4,8,14,20,24};for(int i=0;i<6;i++)if(vv[i]==a)return i;return -1;}
 pair<int,int> step(pair<int,int>s,int a){
  if(kind<2)return {a,s.first};if(kind==2)return {a,vowel(a)>=0?vowel(a):s.second};
  if(kind==3)return {a,a==A-1?0:min(A-1,s.second+1)};
  if(kind==4)return {a,(s.second+(vowel(a)>=0))%A};
  return {a,a==A-1?-1:s.second<0?a:s.second};
 }
 void maps(){for(int a=0;a<27;a++)sites[a]=(key.u*powers[key.e][a]+key.c)%83;seen.fill(false);unionSeen.fill(false);for(auto&v:pseen)v.fill(false);for(auto&v:punionSeen)v.fill(false);}
 const array<int,27>& at(int b,int t,int v){int j=mod((t<49?t:t-align[b]+key.o[b])+v,key.P);
  if(!seen[j]){for(int a=0;a<27;a++)preT[j][a]=tiny?mod(a+j+key.c,tiny):ranks[j+key.P*key.k][sites[a]];preMask[j]=0;for(int a=0;a<A;a++)preMask[j]|=Bits(1)<<preT[j][a];seen[j]=true;}
  if(t<49)return preT[j];if(!pseen[b][j]){for(int a=0;a<27;a++)postT[b][j][a]=tiny?preT[j][a]:charts[b][preT[j][a]];postMask[b][j]=0;for(int a=0;a<A;a++)postMask[b][j]|=Bits(1)<<postT[b][j][a];pseen[b][j]=true;}return postT[b][j];
 }
 Bits unaryBits(int b,int t,int vs,int cr){
  int j=mod(t<49?t:t-align[b]+key.o[b],key.P);bool post=t>=49;
  if(cr<0&&vs==(1<<r)-1){bool&ok=post?punionSeen[b][j]:unionSeen[j];Bits&m=post?postUnion[b][j]:preUnion[j];if(!ok){m=0;for(int v=0;v<r;v++){at(b,t,v);int q=(j+v)%key.P;m|=post?postMask[b][q]:preMask[q];}ok=true;}return m;}
  Bits m=0;for(int v=0;v<r;v++)if(vs>>v&1){auto&T=at(b,t,v);int q=(j+v)%key.P;m|=cr>=0?Bits(1)<<T[cr]:post?postMask[b][q]:preMask[q];}return m;
 }
 int known(int b,int t){return b<(int)crib.size()&&t<(int)crib[b].size()?crib[b][t]:-1;}
 void prep(){cells.clear();knownState.clear();for(int b=0;b<(int)ct.size();b++){auto s=initial();bool yes=true;for(int t=0;t<(int)ct[b].size();t++){
  if(kind==1&&(t==28||t==36)){s=initial();yes=true;}cells.emplace_back(b,t);knownState.push_back(yes?reset(s,t):pair<int,int>{-99,-99});int a=known(b,t);if(a<0)yes=false;else if(yes)s=step(s,a);
 }}letters.resize(cells.size());}
 bool singleton(Dom&d){Bits fixed=0;for(Bits x:d)if(pop(x)==1){if(fixed&x)return false;fixed|=x;}for(Bits&x:d)if(pop(x)>1){x&=~fixed;if(!x)return false;}return true;}
 // Sound overapproximation: unknown future contexts may use any value0..r-1.
 // Known crib-prefix contexts keep their exact reusable table domains.
 bool propagate(int idx,pair<int,int>s,Dom&d,vector<int>&td,vector<unsigned>&ad){
  ad.assign(cells.size(),(1u<<A)-1);for(int z=idx;z<(int)cells.size();z++){auto[b,t]=cells[z];if(known(b,t)>=0)ad[z]=1u<<known(b,t);}
  for(int pass=0;pass<3;pass++){if(!singleton(d))return false;bool changed=false;
   for(int z=idx;z<(int)cells.size();z++){auto[b,t]=cells[z];pair<int,int>ss=z==idx?reset(s,t):knownState[z];int ci=ss.first==-99?-2:index(ss);int vs=ci==-2?(1<<r)-1:ci<0?1:td[ci];unsigned aa=0;Bits allow=0;int used=0;
    for(int v=0;v<r;v++)if(vs>>v&1){auto&T=at(b,t,v);for(unsigned q=ad[z];q;q&=q-1){int a=__builtin_ctz(q),x=T[a];if((d[ct[b][t]]>>x)&1){aa|=1u<<a;allow|=Bits(1)<<x;used|=1<<v;}}}
    if(!aa||!allow)return false;if(ad[z]!=aa){ad[z]=aa;changed=true;}Bits nd=d[ct[b][t]]&allow;if(nd!=d[ct[b][t]]){d[ct[b][t]]=nd;changed=true;}if(ci>=0&&td[ci]!=used){td[ci]=used;changed=true;}
   }if(!changed)break;
  }array<int,83> q;return match(d,q);
 }
 string signature(int idx,pair<int,int>s,const Dom&d,const vector<int>&td){string out;out.resize(12+td.size()+83*16);memcpy(out.data(),&idx,4);memcpy(out.data()+4,&s.first,4);memcpy(out.data()+8,&s.second,4);for(int i=0;i<(int)td.size();i++)out[12+i]=(char)td[i];memcpy(out.data()+12+td.size(),d.data(),83*16);return out;}
 void collect(const Answer&out,const vector<int>&td){
  vector<int>t(td.size());function<void(int)>go=[&](int a){if(a==(int)t.size()){ostringstream ss;ss<<key.c<<'|';for(int v:t)ss<<v<<',';ss<<'|';for(int v:letters)ss<<v;ss<<'|';array<bool,83>used{};for(auto[b,j]:cells)used[ct[b][j]]=true;for(int g=0;g<83;g++)if(used[g])ss<<g<<':'<<out.q[g]<<',';solutions.push_back(ss.str());return;}for(int v=0;v<r;v++)if(td[a]>>v&1){t[a]=v;go(a+1);}};go(0);
 }
 bool dfs(int idx,pair<int,int>s,Dom d,vector<int>td,Answer&out){
  if((++branches&127)==0)check();if(idx==(int)cells.size()){if(!reference.empty()){int diff=0;for(int z=0;z<(int)cells.size();z++){auto[b,t]=cells[z];diff+=letters[z]!=reference[b][t];}if(diff<minDiff)return false;}if(!match(d,out.q))return false;out.status=1;out.key=key;out.pt=ct;for(int z=0;z<(int)cells.size();z++){auto[b,t]=cells[z];out.pt[b][t]=letters[z];}outtau.resize(td.size());for(int i=0;i<(int)td.size();i++)outtau[i]=__builtin_ctz((unsigned)td[i]);if(enumerate){collect(out,td);out.status=0;return false;}return true;}
  vector<unsigned>ad;if(!propagate(idx,s,d,td,ad))return false;string sig=signature(idx,s,d,td);if(!enumerate&&reference.empty()&&dead.count(sig)){hits++;return false;}
  auto[b,t]=cells[idx];s=reset(s,t);int ci=index(s),vs=ci<0?1:td[ci],g=ct[b][t];
  for(int v=0;v<r;v++)if(vs>>v&1){auto nt=td;if(ci>=0)nt[ci]=1<<v;auto&T=at(b,t,v);for(unsigned aa=ad[idx];aa;aa&=aa-1){int a=__builtin_ctz(aa),x=T[a];if(!((d[g]>>x)&1))continue;Dom dd=d;dd[g]=Bits(1)<<x;letters[idx]=a;auto ns=idx+1<(int)cells.size()&&cells[idx+1].second?step(s,a):initial();if(dfs(idx+1,ns,dd,nt,out))return true;}}
  if(!enumerate&&reference.empty()&&dead.size()<30000)dead.insert(move(sig));return false;
 }
 bool exact(Dom d,Answer&out){prep();dead.clear();vector<int>td(contexts.size(),(1<<r)-1);if(tauGiven)for(int i=0;i<(int)td.size();i++)td[i]=1<<heldtau[i];return dfs(0,initial(),d,td,out);}
 bool relax(Dom&d,int b,int lo,int hi){auto s=initial();bool yes=true;
  for(int t=0;t<hi;t++){if(kind==1&&(t==28||t==36)){s=initial();yes=true;}s=reset(s,t);int ci=yes?index(s):-2;int vs=ci==-2?(1<<r)-1:ci<0?1:tauGiven?1<<heldtau[ci]:(1<<r)-1;int cr=known(b,t);
   if(t>=lo){Bits allow=unaryBits(b,t,vs,cr);d[ct[b][t]]&=allow;if(!d[ct[b][t]])return false;}
   if(cr<0)yes=false;else if(yes)s=step(s,cr);
  }return true;
 }
 bool offsetDFS(int b,Dom d,Answer&out){if((++nodes&127)==0)check();if(b==(int)ct.size())return exact(d,out);if(ct[b].size()<=49||offsets[b].size()==1)return offsetDFS(b+1,d,out);for(int o:(supplied?vector<int>{held.o[b]}:offsets[b])){key.o[b]=o;Dom dd=d;array<int,83>q;if(relax(dd,b,49,ct[b].size())&&match(dd,q)&&offsetDFS(b+1,dd,out))return true;}return false;}
 Answer trial(vector<vector<int>> data,vector<vector<int>>cr){ct=move(data);crib=move(cr);Answer out;Dom d;d.fill(ALL83);if(tiny)for(int g=0;g<83;g++)d[g]=g<tiny?(Bits(1)<<tiny)-1:Bits(1)<<g;if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
  for(int b=0;b<(int)ct.size();b++){if(!relax(d,b,0,min(49,(int)ct[b].size())))return out;if(offsets[b].size()==1||supplied){key.o[b]=supplied?held.o[b]:offsets[b][0];if(!relax(d,b,49,ct[b].size()))return out;}}array<int,83>q;if(!match(d,q))return out;offsetDFS(0,d,out);return out;
 }
 Answer run(const vector<vector<int>>&data,const vector<vector<int>>&cr,bool frontier,int&best,Answer&witness,vector<int>&wt){Answer result;nodes=globals=branches=hits=0;int n=0;for(auto&r:data)n+=r.size();try{for(int P:(supplied?vector<int>{held.P}:periods))for(int k:(supplied?vector<int>{held.k}:ks))for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
   if((++globals&63)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;maps();if(!frontier){auto a=trial(data,cr);if(a.status==1){result=a;return result;}continue;}
   auto a=trial(cut(data,best+1),cut(cr,best+1));if(a.status!=1)continue;best++;witness=a;wt=outtau;int lo=best,hi=n+1;while(hi-lo>1){int h=(lo<254&&hi>254)?254:(lo+hi)/2;auto b=trial(cut(data,h),cut(cr,h));if(b.status==1){lo=h;best=h;witness=b;wt=outtau;}else hi=h;}if(best==n){result=witness;return result;}
  }}catch(runtime_error&){result.status=2;}return result;}
};
void jw(ostream&o,const Answer&a,const vector<int>&t){witnessjson(o,a);o<<",\"tau\":";arrayjson(o,t);}
#ifndef JF1190_LIBRARY
int main(int argc,char**argv){if(argc!=3)return 2;ifstream in(argv[1]);Joint en;double seconds;int fd;in>>seconds>>fd>>en.kind>>en.r;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);int nc;in>>nc;for(int i=0;i<nc;i++){int a,b;in>>a>>b;en.contexts.emplace_back(a,b);}auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven){en.heldtau.resize(nc);for(int&a:en.heldtau)in>>a;}if(!in)return 3;if(in.peek()!=EOF){int mark;if(in>>mark){if(mark){en.reference=readrows(in);in>>en.minDiff;}}}
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds(long(seconds*1000));en.init();int best=0,n=0;for(auto&r:data)n+=r.size();Answer last;vector<int>wt;auto a=en.run(data,crib,fd==2,best,last,wt);ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED")<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"branches\":"<<en.branches<<",\"nodes\":"<<en.nodes<<",\"global_settings\":"<<en.globals<<",\"memo_hits\":"<<en.hits<<",\"solved_horizon\":"<<(a.status==1?n:best);if(a.status==1){out<<',';jw(out,a,en.outtau);}if(fd&&a.status==0)out<<",\"first_death_cell\":"<<best+1;if(fd&&a.status!=1&&last.status==1){out<<",\"prefix_witness\":{";jw(out,last,wt);out<<'}';}out<<"}\n";
}
#endif
