// Sound necessary naming domains. All relaxed choices enlarge legal paths.
// Site-set aliases use exact equality and explicit source-letter transport.
#include <map>
#include <set>
struct Fast:Memory {
 struct Req{int b,j;bool post,bos;vector<int> os;};
 struct Group{int glyph;vector<Req> req;};
 vector<Group> groupsFast;array<vector<pair<int,int>>,9> suffixFast;array<array<Bits,24>,9> exactPost{};array<array<bool,24>,9> exactSeen{};
 vector<array<Bits,128>> chartLut;vector<array<Bits,128>> lut; // h * 12 + seven-bit input chunk
 array<Bits,24> fm{};array<bool,24> fs{};
 array<array<Bits,24>,9> pm{};array<array<bool,24>,9> ps{};
 Bits siteMask=0;array<unsigned char,12> chunks{};
 long rejected=0,aliased=0,filtered=0;bool skipAliases=true,sweepOnly=false,fullSweep=false;
 map<Bits,array<int,3>> firstSite;
 void buildLut(){
  chartLut.resize(9*12);for(int b=0;b<9;b++)for(int ch=0;ch<12;ch++){auto& q=chartLut[b*12+ch];q[0]=0;for(int v=1;v<128;v++){int x=ch*7+__builtin_ctz((unsigned)v);q[v]=q[v&(v-1)]|(x<83?Bits(1)<<charts[b][x]:0);}}
  lut.resize(400*12);
  for(int h=0;h<400;h++)for(int ch=0;ch<12;ch++){
   auto& q=lut[h*12+ch];q[0]=0;
   for(int v=1;v<128;v++){int bit=__builtin_ctz((unsigned)v),x=ch*7+bit;q[v]=q[v&(v-1)]|(x<83?Bits(1)<<ranks[h][x]:0);}
  }
 }
 Bits mask(int j){
  if(!fs[j]){Bits m=0;const auto* p=&lut[(j+key.P*key.k)*12];for(int z=0;z<12;z++)m|=p[z][chunks[z]];fm[j]=m;fs[j]=true;}return fm[j];
 }
 Bits chartMask(Bits x,int b){Bits m=0;const auto* p=&chartLut[b*12];for(int z=0;z<12;z++)m|=p[z][(unsigned)(x>>(7*z))&127];return m;}
 Bits unionMask(const Req& q){
  if(q.bos)return mask(q.j);
  if(!q.post){Bits m=0;for(int v=0;v<r;v++)m|=mask((q.j+v)%key.P);return m;}
  if(!ps[q.b][q.j]){Bits m=0;for(int o:q.os)for(int v=0;v<r;v++)m|=mask(mod(q.j+o+v,key.P));pm[q.b][q.j]=chartMask(m,q.b);ps[q.b][q.j]=true;}return pm[q.b][q.j];
 }
 Bits postExact(int b,int j){if(!exactSeen[b][j]){Bits m=0;for(int v=0;v<r;v++)m|=mask((j+v)%key.P);exactPost[b][j]=chartMask(m,b);exactSeen[b][j]=true;}return exactPost[b][j];}
 void prepareGroups(int P){
  for(auto& row:suffixFast)row.clear();
  for(int b=0;b<(int)ct.size();b++){map<int,int>freq;set<pair<int,int>>seen;for(int t=49;t<(int)ct[b].size();t++){auto q=make_pair(ct[b][t],mod(t-align[b],P));if(seen.insert(q).second){suffixFast[b].push_back(q);freq[q.first]++;}}stable_sort(suffixFast[b].begin(),suffixFast[b].end(),[&](auto a,auto z){return freq[a.first]>freq[z.first];});}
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
  fs.fill(false);for(auto& v:ps)v.fill(false);for(auto& v:exactSeen)v.fill(false);
  for(const auto& g:groupsFast){Bits m=d[g.glyph];for(const auto& q:g.req){m&=unionMask(q);if(!m){deaths["prefilter_group_b"+to_string(q.b)+"_j"+to_string(q.j)+"_post"+to_string(q.post)+"_bos"+to_string(q.bos)]++;return false;}}d[g.glyph]=m;}
  // Each body must admit one legal shared offset. Testing it independently
  // in the enlarged common domains is necessary, never a full-model decision.
  for(int b=0;b<(int)ct.size();b++)if(ct[b].size()>49&&offsets[b].size()>1&&!supplied){
   bool possible=false;
   for(int off:offsets[b]){Dom dd=d;bool ok=true;
    for(auto [g,base]:suffixFast[b]){int j=mod(base+off,key.P);dd[g]&=postExact(b,j);if(!dd[g]){ok=false;break;}}
    if(ok){possible=true;break;}
   }
   if(!possible){deaths["prefilter_body_offset_b"+to_string(b)]++;return false;}
  }
  array<int,83> q;if(!match(d,q)){deaths["prefilter_Hall"]++;return false;}return true;
 }
 Answer fastTrial(){
  Answer a;Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
  if(!crib.empty()||tauGiven){resetmaps();return trial(ct,crib);}
  filtered++;if(!prefilter(d)){rejected++;return a;}
  if(sweepOnly){relaxed++;return a;}
  resetmaps();relaxed++;for(int b=0;b<(int)ct.size();b++)if(offsets[b].size()==1||supplied)key.o[b]=supplied?held.o[b]:offsets[b][0];
  offsetsDFS(0,d,a);return a;
 }
 Answer runFast(const vector<vector<int>>& data,const vector<vector<int>>& cr){
  ct=data;crib=cr;Answer out;array<int,27> savedTau{};buildLut();skipAliases=skipAliases&&crib.empty()&&!tauGiven&&sigma.empty();nodes=globals=branches=relaxed=memoHits=rejected=aliased=filtered=0;
  // Exact set quotient includes only site-set equality; all other transformations
  // require separate symbolic-table proof in bp1206_quotient.cpp.
  struct Entry{int u,e,c;Bits mask;array<unsigned char,12> chunks;bool representative;};vector<Entry> entries;
  firstSite.clear();for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
   Bits m=0;for(int a=0;a<A;a++)m|=Bits(1)<<((u*powers[e][a]+c)%83);auto item=firstSite.emplace(m,array<int,3>{u,e,c});Entry q{u,e,c,m,{},item.second};for(int z=0;z<12;z++)q.chunks[z]=(unsigned)(m>>(7*z))&127;entries.push_back(q);
  }
  try{
   for(int P:(supplied?vector<int>{held.P}:periods)){
    prepareGroups(P);
    for(int k:(supplied?vector<int>{held.k}:ks))for(const auto& entry:entries){
     if((++globals&127)==0)check();key=Key{};key.P=P;key.k=k;key.u=entry.u;key.e=entry.e;key.c=entry.c;
     if(skipAliases&&!entry.representative){aliased++;continue;}
     siteMask=entry.mask;chunks=entry.chunks;auto a=fastTrial();if(exactEntries){a.status=3;return a;}if(a.status==1){if(!fullSweep)return a;if(out.status!=1){out=a;savedTau=outtau;}}
    }
   }
  }catch(runtime_error&){out.status=2;}if(fullSweep&&out.status==1)outtau=savedTau;return out;
 }
};
