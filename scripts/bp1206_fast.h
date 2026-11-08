// Sound necessary naming domains. All relaxed choices enlarge legal paths.
// Site-set aliases use exact equality and explicit source-letter transport.
#include <map>
#include <set>
struct Fast:Memory {
 struct Req{int b,j;bool post,bos;vector<int> os;};
 struct Group{int glyph;vector<Req> req;};
 vector<Group> groupsFast;
 vector<array<Bits,128>> lut; // h * 12 + seven-bit input chunk
 array<Bits,24> fm{};array<bool,24> fs{};
 array<array<Bits,24>,9> pm{};array<array<bool,24>,9> ps{};
 Bits siteMask=0;array<unsigned char,12> chunks{};
 long rejected=0,aliased=0,filtered=0;bool skipAliases=true,sweepOnly=false,fullSweep=false;
 map<Bits,array<int,3>> firstSite;
 void buildLut(){
  lut.resize(400*12);
  for(int h=0;h<400;h++)for(int ch=0;ch<12;ch++){
   auto& q=lut[h*12+ch];q[0]=0;
   for(int v=1;v<128;v++){int bit=__builtin_ctz((unsigned)v),x=ch*7+bit;q[v]=q[v&(v-1)]|(x<83?Bits(1)<<ranks[h][x]:0);}
  }
 }
 Bits mask(int j){
  if(!fs[j]){Bits m=0;const auto* p=&lut[(j+key.P*key.k)*12];for(int z=0;z<12;z++)m|=p[z][chunks[z]];fm[j]=m;fs[j]=true;}return fm[j];
 }
 Bits chartMask(Bits x,int b){Bits m=0;while(x){int z=low(x);x&=x-1;m|=Bits(1)<<charts[b][z];}return m;}
 Bits unionMask(const Req& q){
  if(q.bos)return mask(q.j);
  if(!q.post){Bits m=0;for(int v=0;v<r;v++)m|=mask((q.j+v)%key.P);return m;}
  if(!ps[q.b][q.j]){Bits m=0;for(int o:q.os)for(int v=0;v<r;v++)m|=mask(mod(q.j+o+v,key.P));pm[q.b][q.j]=chartMask(m,q.b);ps[q.b][q.j]=true;}return pm[q.b][q.j];
 }
 void prepareGroups(int P){
  vector<vector<Req>> gg(83);
  for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++){
   Req q{b,mod(t<49?t:t-align[b],P),t>=49,t==0,supplied?vector<int>{held.o[b]}:offsets[b]};
   auto& g=gg[ct[b][t]];
   if(none_of(g.begin(),g.end(),[&](const Req&a){return a.j==q.j&&a.post==q.post&&a.bos==q.bos&&(!q.post||a.b==q.b);}))g.push_back(q);
  }
  groupsFast.clear();for(int g=0;g<83;g++)if(!gg[g].empty())groupsFast.push_back({g,gg[g]});
  stable_sort(groupsFast.begin(),groupsFast.end(),[](const Group&a,const Group&b){return a.req.size()>b.req.size();});
 }
 bool prefilter(Dom& d){
  fs.fill(false);for(auto& v:ps)v.fill(false);
  for(const auto& g:groupsFast){Bits m=d[g.glyph];for(const auto& q:g.req){m&=unionMask(q);if(!m)return false;}d[g.glyph]=m;}
  array<int,83> q;return match(d,q);
 }
 Answer fastTrial(){
  Answer a;Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
  if(!crib.empty()||tauGiven)return trial(ct,crib);
  filtered++;if(!prefilter(d)){rejected++;return a;}
  if(sweepOnly){relaxed++;return a;}
  relaxed++;for(int b=0;b<(int)ct.size();b++)if(offsets[b].size()==1||supplied)key.o[b]=supplied?held.o[b]:offsets[b][0];
  offsetsDFS(0,d,a);return a;
 }
 Answer runFast(const vector<vector<int>>& data,const vector<vector<int>>& cr){
  ct=data;crib=cr;Answer out;array<int,27> savedTau{};buildLut();skipAliases=skipAliases&&crib.empty()&&!tauGiven&&sigma.empty();nodes=globals=branches=relaxed=memoHits=rejected=aliased=filtered=0;
  // Exact set quotient includes only site-set equality; all other transformations
  // require separate symbolic-table proof in bp1206_quotient.cpp.
  firstSite.clear();for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
   Bits m=0;for(int a=0;a<A;a++)m|=Bits(1)<<((u*powers[e][a]+c)%83);firstSite.emplace(m,array<int,3>{u,e,c});
  }
  try{
   for(int P:(supplied?vector<int>{held.P}:periods)){
    prepareGroups(P);
    for(int k:(supplied?vector<int>{held.k}:ks))for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
     if((++globals&127)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;
     siteMask=0;for(int a=0;a<A;a++)siteMask|=Bits(1)<<((u*powers[e][a]+c)%83);
     if(skipAliases&&firstSite[siteMask]!=array<int,3>{u,e,c}){aliased++;continue;}
     for(int z=0;z<12;z++)chunks[z]=(unsigned)(siteMask>>(7*z))&127;
     resetmaps();auto a=fastTrial();if(a.status==1){if(!fullSweep)return a;if(out.status!=1){out=a;savedTau=outtau;}}
    }
   }
  }catch(runtime_error&){out.status=2;}if(fullSweep&&out.status==1)outtau=savedTau;return out;
 }
};
