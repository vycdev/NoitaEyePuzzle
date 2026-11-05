// Paid-reset search shares all9reset prefixes and propagates ready forks.
// Exact PGL reset normalization; complete prefix-compatible states cached once.
// Exact affine glyph naming extension of the pinned finite puzzle recipes.
#include "fm1077_recipe.hpp"
#include <chrono>
#include <functional>
struct Map {int a,b;};
int main(int argc,char**argv){
 init();primePow[0]=1;for(int i=1;i<82;i++)primePow[i]=primePow[i-1]*2%83;
 string name=argv[1];uint64_t lo=0,hi=stoull(argv[2]);double cap=atof(argv[3]);int limit=atoi(argv[4]);int fault=0;bool lawOnly=false;bool identityOnly=argc>5&&atoi(argv[5]);int onlyMap=argc>6?atoi(argv[6]):-1;
 bool NA=name=="AQ82"||name=="AT82"||name=="ABIT82"||name=="AQ41"||name=="DTRI"||name=="S3C7C41";bool enforce=NA&&name!="DTRI"&&name!="S3C7C41";bool qFold=NA&&name!="S3C7C41"&&!identityOnly;
 Model m;if(!NA)m=model(name);bool fast=!NA&&(m.b||name=="WALL81"||name=="WALL82"||name=="FOLDA81");
 int B;cin>>B;vector<vector<int>>original(B);for(auto&r:original){int n;cin>>n;r.resize(n);for(int&y:r)cin>>y;}
 auto start=chrono::steady_clock::now();auto expired=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap;};bool timed=false,overflow=false;
 vector<uint64_t>admissibleCoreKeys;vector<pair<uint64_t,vector<vector<int>>>>witnesses;vector<Map>maps;uint64_t legal=0,admissible=0,coreCount=0,firstkey=0,tried=0,pruned=0,mapDone=0;bool unique=true;vector<vector<int>>first;
 vector<int>bank=NA?vector<int>(27):m.bank;if(NA)for(int a=0;a<27;a++)bank[a]=83*a/27;
 vector<int>law(NA?82*82*82:0,1);if(enforce)for(int c=0;c<82*82*82;c++)law[c]=na_legal(name,c/(82*82)+1,c/82%82,c%82);

 bool groupFast=!NA&&!fast;int ng=groupFast?m.gen.size():0;
 struct Canon{int key,state;array<int,3>plain;};vector<Canon>canon;vector<array<uint8_t,83>>foldPerms;vector<int>foldIndex;
 vector<array<int8_t,83>>reads;vector<array<int,3>>transition;
 if(groupFast){
  vector<array<uint8_t,83>>perms(hi);reads.resize(hi);transition.resize(hi);
  int NN=m.n;vector<int>index(NN*NN*NN,-1);int third=name=="FOLDMOB"?81:0;
  auto code=[&](const auto&p){return(p[0]*NN+p[1])*NN+p[third];};
  for(uint64_t key=0;key<hi;key++){auto p=reset(m,key);for(int j=0;j<83;j++)perms[key][j]=p[j];index[code(p)]=key;reads[key].fill(-1);for(int a=0;a<27;a++)reads[key][p[bank[a]]]=a;}
  for(uint64_t key=0;key<hi;key++)for(int g=0;g<ng;g++){int code2=(perms[key][m.gen[g][0]]*NN+perms[key][m.gen[g][1]])*NN+perms[key][m.gen[g][third]];transition[key][g]=index[code2];if(transition[key][g]<0)return 2;}
  if(name=="FOLDMOB"){
   for(uint64_t key=0;key<hi;key++){int state=key;array<int,3>a;bool ok=true;int yy[3]={0,1,81};for(int j=0;j<3;j++){a[j]=reads[state][yy[j]];if(a[j]<0){ok=false;break;}state=transition[state][a[j]%3];}if(ok)canon.push_back({int(key),state,a});}
   foldPerms.swap(perms);foldIndex.swap(index);
  }
 }
 // Exact finite-reset constraints, used instead of scanning every24-bit key.
 // Fixed positions, pair flips and short factoradic tails describe the full
 // paid domain; unobserved entries are completed and paid keys are retained.
 auto constrained=[&](const vector<vector<int>>&ct,int aa,int bb){
  vector<vector<int>>groups;
  if(m.b==2){for(int j=0;j<24;j++)groups.push_back({2*j,2*j+1});}
  else if(m.b==9){groups.push_back({0,1,2,3,4,5,6,7,8});groups.push_back({13,14,15,16,17});}
  else{vector<int>g;for(int j=m.n-11;j<m.n;j++)g.push_back(j);groups.push_back(g);}
  vector<int>gid(83,-1);Perm f=ident(),iv=ident();for(size_t g=0;g<groups.size();g++)for(int j:groups[g]){gid[j]=g;f[j]=-1;iv[j]=-1;}
  auto ranks=[&](){vector<uint64_t>rr;for(auto&g:groups){vector<int>pool;for(int y:g)if(iv[y]<0)pool.push_back(y);int h=0;vector<int>z;for(int j:g)z.push_back(f[j]<0?pool[h++]:f[j]);uint64_t rank=0;for(size_t j=0;j<z.size();j++){int d=0;for(size_t k=j+1;k<z.size();k++)d+=z[k]<z[j];rank+=d*fac[z.size()-j-1];}rr.push_back(rank);}return rr;};
  auto lower=[&](){if(m.b==2){uint64_t r=0;for(int j=0;j<24;j++)if(f[2*j]==2*j+1||f[2*j+1]==2*j)r|=uint64_t(1)<<j;return r;}auto rr=ranks();if(m.b==9)return rr[0]+fac[9]*rr[1];return rr[0]/(name=="FOLDA81"?2:1);};
  auto pt=ct;
  function<void()>complete=[&](){
   if(expired()){timed=true;return;}if(lower()>=hi)return;
   int site=-1;for(auto&g:groups)for(int j:g)if(f[j]<0){site=j;break;}
   if(site>=0){for(int y:groups[gid[site]])if(iv[y]<0){f[site]=y;iv[y]=site;complete();f[site]=-1;iv[y]=-1;if(timed||overflow)return;}return;}
   uint64_t key=0;auto rr=ranks();if(m.b==2){for(int j=0;j<24;j++)if(f[2*j]!=2*j)key|=uint64_t(1)<<j;}
   else if(m.b==9)key=rr[0]+fac[9]*rr[1];else{if(name=="FOLDA81"){int parity=0;auto&g=groups[0];for(size_t i=0;i<g.size();i++)for(size_t j=i+1;j<g.size();j++)parity^=f[g[i]]>f[g[j]];if(parity)return;}key=rr[0]/(name=="FOLDA81"?2:1);}
   if(key>=hi)return;legal++;witnesses.push_back({key,pt});maps.push_back({aa,bb});if(witnesses.size()>=limit)overflow=true;
  };
  struct TNode{int parent,y;vector<int>child;};vector<TNode>tree(1,{-1,-1,{}});vector<vector<int>>paths(B);
  for(int b=0;b<B;b++){int at=0;for(int y:ct[b]){int next=-1;for(int z:tree[at].child)if(tree[z].y==y)next=z;if(next<0){next=tree.size();tree.push_back({at,y,{}});tree[at].child.push_back(next);}at=next;paths[b].push_back(at);}}
  vector<FastState>state(tree.size());state[0]=fastInitial(ident());vector<int>plain(tree.size(),-1);uint64_t nodes=0;
  function<void(vector<int>&)>dfs=[&](vector<int>&front){
   nodes++;if((nodes&1023)==0&&expired()){timed=true;return;}
   if(front.empty()){for(int b=0;b<B;b++)for(size_t t=0;t<paths[b].size();t++)pt[b][t]=plain[paths[b][t]];complete();return;}
   int chosen=0,best=84;vector<pair<int,int>>options;
   for(size_t h=0;h<front.size();h++){int nd=front[h],y=tree[nd].y;const auto&fs=state[tree[nd].parent];vector<pair<int,int>>possible;
    if(iv[y]>=0){int a=fastDecode(m,fs,iv[y]);if(a>=0)possible.push_back({iv[y],a});}else for(int pos:groups[gid[y]])if(f[pos]<0){int a=fastDecode(m,fs,pos);if(a>=0)possible.push_back({pos,a});}
    if(possible.empty())return;if((int)possible.size()<best){best=possible.size();chosen=h;options=std::move(possible);if(best==1)break;}
   }
   int nd=front[chosen],y=tree[nd].y;auto fs=state[tree[nd].parent];auto next=front;next.erase(next.begin()+chosen);next.insert(next.end(),tree[nd].child.begin(),tree[nd].child.end());
   for(auto pa:options){int pos=pa.first,a=pa.second;bool added=iv[y]<0;if(added){f[pos]=y;iv[y]=pos;if(lower()>=hi){f[pos]=-1;iv[y]=-1;continue;}}
    state[nd]=fs;fastMove(m,state[nd],a);plain[nd]=a;dfs(next);if(added){f[pos]=-1;iv[y]=-1;}if(timed||overflow)return;}
  };
  auto front=tree[0].child;dfs(front);tried+=nodes;
 };

 vector<uint64_t>eligible;if(enforce)for(int c=0;c<82*82*82;c++)if(law[c])for(int q=0;q<(identityOnly?83:1);q++)eligible.push_back(uint64_t(c)*83+q);
 for(int aa=1;aa<83&&!timed&&!overflow;aa++)for(int bb=0;bb<83&&!timed&&!overflow;bb++){
 if(identityOnly&&(aa!=1||bb!=0))continue;if(onlyMap>=0&&(aa-1)*83+bb!=onlyMap)continue;if(expired()){timed=true;break;}int ai=1;while(ai*aa%83!=1)ai++;auto ct=original;for(auto&r:ct)for(int&y:r)y=mod(ai*(y-bb),83);
 // For these domains all locations outside the stated small suffix/pairs are fixed.
 if(fast){vector<int>fixed(83,1);if(m.b==2){for(int j=0;j<48;j++)fixed[j]=0;}else if(m.b==9){for(int j=0;j<9;j++)fixed[j]=0;for(int j=13;j<18;j++)fixed[j]=0;}else{for(int j=m.n-11;j<m.n;j++)fixed[j]=0;}
 bool possible=true;for(const auto&r:ct){auto fs=fastInitial(ident());for(int y:r){if(!fixed[y])break;int a=fastDecode(m,fs,y);if(a<0){possible=false;break;}fastMove(m,fs,a);}if(!possible)break;}
 if(!possible){pruned+=hi;mapDone++;continue;}}
 if(fast){constrained(ct,aa,bb);if(!timed&&!overflow)mapDone++;continue;}

 if(name=="FOLDMOB"&&ct[0].size()>=3&&ct[0][0]<82&&ct[0][1]<82&&ct[0][2]<82&&ct[0][0]!=ct[0][1]&&ct[0][0]!=ct[0][2]&&ct[0][1]!=ct[0][2]){
  int ty=foldIndex[(ct[0][0]*82+ct[0][1])*82+ct[0][2]];Perm invTy;for(int j=0;j<83;j++)invTy[foldPerms[ty][j]]=j;auto normalized=ct;for(auto&r:normalized)for(int&y:r)y=invTy[y];auto pt=ct;
  for(size_t ci=0;ci<canon.size();ci++){if((ci&4095)==0&&expired()){timed=true;break;}tried++;auto c=canon[ci];bool ok=true;for(int j=0;j<3;j++)pt[0][j]=c.plain[j];
   for(int b=0;b<B&&ok;b++){int state=b==0?c.state:c.key;for(size_t t=b==0?3:0;t<normalized[b].size();t++){int a=reads[state][normalized[b][t]];if(a<0){ok=false;break;}pt[b][t]=a;state=transition[state][a%3];}}
   if(ok){const auto&p=foldPerms[c.key];const auto&Ty=foldPerms[ty];int key=foldIndex[(Ty[p[0]]*82+Ty[p[1]])*82+Ty[p[81]]];legal++;witnesses.push_back({uint64_t(key),pt});maps.push_back({aa,bb});if(witnesses.size()>=limit){overflow=true;break;}}
  }
  if(!timed&&!overflow)mapDone++;continue;
 }
 if(groupFast){auto pt=ct;for(uint64_t key=0;key<hi;key++){if((key&4095)==0&&expired()){timed=true;break;}tried++;bool ok=true;for(int b=0;b<B&&ok;b++){int state=key;for(size_t t=0;t<ct[b].size();t++){int a=reads[state][ct[b][t]];if(a<0){ok=false;break;}pt[b][t]=a;state=transition[state][a%ng];}}if(ok){legal++;witnesses.push_back({key,pt});maps.push_back({aa,bb});if(witnesses.size()>=limit){overflow=true;break;}}}if(!timed&&!overflow)mapDone++;continue;}
 auto pt=ct;Perm resetBase=ident();int resetParity=0;if(fast){resetBase=reset(m,lo);if(name=="FOLDA81"){auto z=unrank(m.n,2*lo);copy(z.begin(),z.end(),resetBase.begin());}}
 int lastcore=-1;bool coreok=true;
 for(uint64_t ii=0;ii<(enforce?eligible.size():qFold?hi/83:hi);ii++){uint64_t key=enforce?eligible[ii]:qFold?ii*83:ii;if((key&4095)==0&&expired()){timed=true;break;}tried++;int k=0,u=0,v=0,q=0;if(NA){uint64_t z=key;q=z%83;z/=83;v=z%82;z/=82;u=z%82;k=z/82+1;int core=key/83;if(core!=lastcore){lastcore=core;coreok=!enforce||law[core];if(coreok){coreCount++;if(lawOnly)admissibleCoreKeys.push_back(key-key%83);}}if(!coreok){uint64_t end=min(hi,(key/83+1)*83);key=end-1;continue;}}if(qFold&&q!=0)continue;admissible++;if(lawOnly)continue;
  auto ini=fast?resetBase:NA?na_reset(name,q):reset(m,key);if(fast&&name=="FOLDA81"&&resetParity)swap(ini[m.n-2],ini[m.n-1]);auto deck=ini;auto fs=fastInitial(ini),fis=fs;bool ok=true;
  for(size_t b=0;b<ct.size()&&ok;b++){if(fault!=2||b==0){deck=ini;fs=fis;}int prev=0,written=0;
   for(int y:ct[b]){int a=-1;Perm action;
    if(fast){if(fault==1){for(int x=0;x<27;x++){auto next=fs;fastMove(m,next,x);if(fastRead(m,next,x)==y){a=x;fs=next;break;}}}else{a=fastDecode(m,fs,y);if(a>=0)fastMove(m,fs,a);}}
    else if(fault==1){for(int x=0;x<27;x++){auto act=NA?na_update(name,k,u,v,x,prev):m.gen[x%m.gen.size()];if(deck[act[bank[x]]]==y){a=x;action=act;break;}}}
    else{for(int x=0;x<27;x++)if(deck[bank[x]]==y){a=x;break;}if(a>=0)action=NA?na_update(name,k,u,v,a,prev):m.gen[a%m.gen.size()];}
    if(a<0){ok=false;break;}pt[b][written++]=a;if(!fast){Perm next;for(int x=0;x<83;x++)next[x]=deck[action[x]];deck=next;}prev=a;
   }
  }
  if(ok){if(!legal){firstkey=key;first=pt;}else if(pt!=first)unique=false;legal++;witnesses.push_back({key,pt}); maps.push_back({aa,bb});if(witnesses.size()>=limit){overflow=true;break;}}
  if(fast){if(m.b){for(int j=0;j<m.k;j++)if(next_permutation(resetBase.begin()+m.b*j,resetBase.begin()+m.b*(j+1)))break;}else{nextLex(resetBase,m.n,resetParity);if(name=="FOLDA81")nextLex(resetBase,m.n,resetParity);}}
 }

 if(!timed&&!overflow)mapDone++;
 }
 cout<<"{\"status\":\""<<(timed?"UNRESOLVED_TIME":overflow?"UNRESOLVED_STORAGE":"COMPLETE")<<"\",\"nominal_domain\":"<<hi*6806<<",\"maps_complete\":"<<mapDone<<",\"maps_total\":6806,\"keys_tested\":"<<tried<<",\"whole_keys_pruned\":"<<pruned<<",\"q_fold_multiplicity\":"<<(qFold?83:1)<<",\"witnesses\":[";
 for(size_t i=0;i<witnesses.size();i++){if(i)cout<<',';cout<<"{\"key\":"<<witnesses[i].first<<",\"affine\":["<<maps[i].a<<','<<maps[i].b<<"],\"text\":";emitText(witnesses[i].second);cout<<'}';}cout<<"]}\n";
}
