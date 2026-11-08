// Persistent tree for synthetic/public Noita LP puzzles. Only proved conflicts prune.
#include "sp1198_base.hpp"
#include <map>
struct Fact {int t;U mask;};
struct Stat {long long seen=0,fp=0,ng=0,search=0,open=0,groups=0;double seconds=0;};
struct SEngine:Engine {
 int startDepth=0,stopNodes=0;long long resumeSkip=0,cursor=0,emitted=0; vector<vector<int>> resumeFrontier,pending; vector<vector<Fact>> importedNg; int Bsteps=0,share=1,undoMutant=0,reverseChildren=0,target=12,groupStart=0,groupEnd=3,mode=0,maxNg=20000,minimize=1;
 long long searches=0,branchSteps=0,namingSteps=0,letterSteps=0,ngChecks=0,ngHits=0,minCalls=0;
 vector<Fact> facts;vector<vector<Fact>> nogoods;vector<Mark> pathMarks;vector<int> path;vector<Stat> levels;vector<vector<int>> frontier;vector<int> order,walk;vector<vector<int>> bigram,words;
 vector<U> groups;long long FMAX=0;bool truncated=false,rootOK=false;ofstream events;vector<pair<vector<int>,set<string>>> survivors;
 void init(vector<vector<int>> data,vector<vector<int>> cr){
  ct=data;crib=cr;B=ct.size();F=2*B;hv.fill(0);memset(req,0,sizeof(req));q.fill(ALL);dt.clear();rt.clear();dead.clear();ans=Result{};occ.assign(N,0);
  letterDomains.clear();for(auto&r:ct){letterDomains.emplace_back(r.size(),(U(1)<<A)-1);for(int g:r)occ[g]++;}
  fb.resize(F);end.resize(F);origin.resize(F);
  for(int f=0;f<F;f++){int b=f%B;fb[f]=b;s[f]=Saved{};origin[f]=f<B?0:(reset-align[b]%P+P)%P;s[f].j=origin[f];s[f].pos=f<B?0:min(reset,(int)ct[b].size());end[f]=f<B?min(reset,(int)ct[b].size()):(int)ct[b].size();}
  if(!suppliedSig.empty())for(int x=0;x<N;x++)q[suppliedSig[x]]=Bits(1)<<x;
  if(!suppliedH.empty())for(int a=0;a<A;a++)if(suppliedH[a]>=0)hv[suppliedH[a]]|=U(1)<<a;
  rootOK=propagate();levels.resize(target+1);
 }
 void apply(Fact x){for(int b=groupStart;b<min(B,groupEnd);b++)if(x.t<(int)ct[b].size())letterDomains[b][x.t]&=x.mask;}
 bool ngHit(){if(!share)return false;for(auto& ng:nogoods){ngChecks++;bool hit=true;for(auto x:ng){U have=(U(1)<<A)-1;for(auto f:facts)if(f.t==x.t)have&=f.mask;if((have&x.mask)!=have){hit=false;break;}}if(hit){ngHits++;return true;}}return false;}
 // 0 complete UNSAT, 1 SAT, 2 not exhausted. A cap never supplies a proof.
 int bounded(int& remaining,int depth=0){
  check();if(remaining<=0)return 2;remaining--;searches++;
  int g=-1,c=N+1;for(int z=0;z<N;z++)if(pc(q[z])>1&&(pc(q[z])<c||(pc(q[z])==c&&(g<0||occ[z]>occ[g])))){g=z;c=pc(q[z]);}
  int f=-1,bc=K+1,sc=10000;for(int z=0;z<F;z++)if(s[z].pos<end[z]){auto T=table(z);int nc=0,ns=0;for(int v=0;v<K;v++){Bits d=support(z,v,T);nc+=d!=0;ns+=pc(d);}if(!nc)return 0;if(nc<bc||(nc==bc&&ns<sc)){f=z;bc=nc;sc=ns;}}
  bool name=g>=0&&(depth%2==0||f<0),unknown=false;
  if(name){namingSteps++;for(int x:valueOrder)if(q[g]&(Bits(1)<<x)){if(remaining<=0)return 2;remaining--;branchSteps++;Mark m=mark();setq(g,Bits(1)<<x);int z=propagate()?bounded(remaining,depth+1):0;undo(m);if(z==1)return 1;if(z==2)unknown=true;}}
  else if(f>=0){letterSteps++;Saved old=s[f];for(int v:action_order(f)){if(remaining<=0)return 2;remaining--;branchSteps++;Mark m=mark();int z=push(f,v)?bounded(remaining,depth+1):0;undo(m);s[f]=old;if(z==1)return 1;if(z==2)unknown=true;}}
  else {int z=-1;U fixed=0;for(int v=0;v<K;v++)fixed|=hv[v];if(enumerate)for(int a=0;a<A;a++)if(!(fixed&(U(1)<<a))){z=a;break;}
   if(z>=0){for(int v=0;v<K;v++){if(remaining<=0)return 2;remaining--;Mark m=mark();hv[v]|=U(1)<<z;int r=bounded(remaining,depth+1);undo(m);if(r==1)return 1;if(r==2)unknown=true;}}
   else {bool ok=leaf();return ok?1:0;}
  }return unknown?2:0;
 }
 void emit(int d,const vector<int>& p,const char* reason,double sec){events<<"{\"depth\":"<<d<<",\"prefix\":";arr(events,p);events<<",\"reason\":\""<<reason<<"\",\"seconds\":"<<sec<<",\"nogoods\":"<<nogoods.size()<<"}\n";emitted++;cursor++;if(levels[d].seen%100==0)events.flush();if(stopNodes&&emitted>=stopNodes)throw runtime_error("CAP");}
 void learn(){
  if(!share||nogoods.size()>=(size_t)maxNg)return;vector<Fact> ng=facts;
  if(minimize){
   auto qq=q;auto hh=hv;auto rr=rt;auto dd=dt;auto ss=s;auto dom=letterDomains;vector<U> reqcopy(3*83*83);memcpy(reqcopy.data(),req,sizeof(req));
   for(size_t drop=0;drop<ng.size();){
    q.fill(ALL);hv.fill(0);memset(req,0,sizeof(req));dt.clear();rt.clear();for(auto&r:letterDomains)fill(r.begin(),r.end(),(U(1)<<A)-1);
    if(!suppliedSig.empty())for(int x=0;x<N;x++)q[suppliedSig[x]]=Bits(1)<<x;
    if(!suppliedH.empty())for(int a=0;a<A;a++)if(suppliedH[a]>=0)hv[suppliedH[a]]|=U(1)<<a;
    for(int f=0;f<F;f++){s[f]=Saved{};s[f].pos=f<B?0:min(reset,(int)ct[fb[f]].size());s[f].j=origin[f];}
    for(size_t k=0;k<ng.size();k++)if(k!=drop)apply(ng[k]);minCalls++;
    if(!propagate())ng.erase(ng.begin()+drop);else drop++;
   }
   q=qq;hv=hh;rt=std::move(rr);dt=std::move(dd);s=ss;letterDomains=std::move(dom);memcpy(req,reqcopy.data(),sizeof(req));
  }
  for(auto& old:nogoods){if(old.size()!=ng.size())continue;bool eq=true;for(size_t i=0;i<ng.size();i++)eq&=old[i].t==ng[i].t&&old[i].mask==ng[i].mask;if(eq)return;}nogoods.push_back(std::move(ng));
 }
 void pop(){int t=path.size()-1;if(!undoMutant)undo(pathMarks.back());pathMarks.pop_back();for(int b=groupStart;b<min(B,groupEnd);b++)letterDomains[b][t]=(U(1)<<A)-1;path.pop_back();facts.pop_back();}
 int pushLetter(int a){int t=path.size();pathMarks.push_back(mark());path.push_back(a);facts.push_back({t,U(1)<<a});apply(facts.back());if(ngHit())return 1;if(!propagate())return 2;int budget=Bsteps;if(budget){int z=bounded(budget);if(!z)return 3;}return 0;}
 bool moveParent(const vector<int>&p){size_t k=0;while(k<path.size()&&k<p.size()&&path[k]==p[k])k++;while(path.size()>k)pop();for(;k<p.size();k++){int z=pushLetter(p[k]);if(z){learn();return false;}}return true;}
 vector<int> children(const vector<int>&p){auto v=p.empty()?order:bigram[p.back()];if(reverseChildren)reverse(v.begin(),v.end());return v;}
 #include "sp1198_chunk_methods.inc"
 void runLevel(int d){
  pending.reserve(0);auto& next=pending;long long visit=0;cursor=resumeSkip;
  for(auto&p:frontier){auto ch=children(p);if(visit+(long long)ch.size()<=resumeSkip){visit+=ch.size();continue;}bool parentOK=moveParent(p);vector<U> deadgroups;
   if(mode==1&&parentOK){for(U mask:groups){Mark mk=mark();Fact f{(int)p.size(),mask};facts.push_back(f);apply(f);levels[d].groups++;bool bad=ngHit()||!propagate();if(bad){learn();deadgroups.push_back(mask);}undo(mk);facts.pop_back();for(int b=groupStart;b<min(B,groupEnd);b++)letterDomains[b][p.size()]=(U(1)<<A)-1;}}
   for(int a:ch){if(visit++<resumeSkip)continue;check();auto tick=chrono::steady_clock::now();int reason=parentOK?0:1;for(U g:deadgroups)if(g&(U(1)<<a))reason=1;
    if(!reason)reason=pushLetter(a);else if(parentOK){pathMarks.push_back(mark());path.push_back(a);facts.push_back({(int)p.size(),U(1)<<a});apply(facts.back());}
    auto pp=p;pp.push_back(a);auto& st=levels[d];st.seen++;const char* why=reason==1?"nogood":reason==2?"fixed_point":reason==3?"bounded_search":"open";
    if(reason){if(reason==1)st.ng++;if(reason==2)st.fp++;if(reason==3)st.search++;if(reason!=1)learn();}
    else {st.open++;next.push_back(pp);if(d==target&&enumerate){keys.clear();auto mk=mark();auto saved=s;dfs(0);undo(mk);s=saved;if(!keys.empty())survivors.push_back({pp,keys});}}
    double sec=chrono::duration<double>(chrono::steady_clock::now()-tick).count();st.seconds+=sec;emit(d,pp,why,sec);if(parentOK)pop();
   }
  }
  if(FMAX&&next.size()>(size_t)FMAX){next.resize(FMAX);truncated=true;}frontier=std::move(next);pending.clear();resumeSkip=0;cursor=0;
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);SEngine e;int en;in>>e.N>>e.A>>e.B>>e.kind>>e.P>>e.seconds>>e.L>>en;e.enumerate=en;in>>e.K>>e.reset>>e.Bsteps>>e.share>>e.undoMutant>>e.reverseChildren>>e.target>>e.groupStart>>e.groupEnd>>e.mode>>e.FMAX>>e.maxNg>>e.minimize>>e.startDepth>>e.resumeSkip>>e.stopNodes;
 e.valueOrder=rv(in);e.order=rv(in);e.bigram=rows(in);e.words=rows(in);e.walk=rv(in);e.resumeFrontier=rows(in);e.pending=rows(in);int ngCount;in>>ngCount;for(int i=0;i<ngCount;i++){auto r=rv(in);vector<Fact> ng;for(size_t j=0;j<r.size();j+=2)ng.push_back({r[j],(U)r[j+1]});e.importedNg.push_back(ng);}auto gg=rv(in);for(auto g:gg)e.groups.push_back(g);auto data=rows(in),crib=rows(in);e.suppliedSig=rv(in);e.suppliedH=rv(in);e.align=rv(in);e.maps.resize(e.B);for(auto&b:e.maps){b.resize(2);for(auto&p:b){p.resize(e.P);for(auto&j:p)j=rv(in);}}
 e.ALL=(Bits(1)<<e.N)-1;if(!in)return 3;auto start=chrono::steady_clock::now();e.deadline=start+chrono::milliseconds((long)(1000*e.seconds));e.events.open(string(argv[2])+".events.jsonl");int completed=e.startDepth;bool capped=false;
 try{e.init(data,crib);e.frontier=e.resumeFrontier.empty()?vector<vector<int>>{{}}:e.resumeFrontier;e.nogoods=e.importedNg;if(e.rootOK&&e.mode==4){int b=2147483647;e.bounded(b);}else if(e.rootOK&&e.mode==2)e.chunkdfs();else if(e.rootOK)for(int d=e.startDepth+1;d<=e.target;d++){if(e.mode==3){int z=e.pushLetter(e.walk[d-1]);auto& st=e.levels[d];st.seen++;if(z==1)st.ng++;else if(z==2)st.fp++;else if(z==3)st.search++;else st.open++;e.emit(d,e.path,z?"pruned":"open",0);if(z)break;}else e.runLevel(d);completed=d;e.events.flush();if(e.frontier.empty())break;}}catch(runtime_error&){capped=true;}
 ofstream o(argv[2]);o.precision(15);o<<"{\"status\":\""<<(capped?"CAPPED":"COMPLETE")<<"\",\"root_conflict\":"<<(!e.rootOK?"true":"false")<<",\"completed_depth\":"<<completed<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"levels\":[";
 for(int d=1;d<=e.target;d++){if(d>1)o<<',';auto s=e.levels[d];o<<"{\"depth\":"<<d<<",\"nodes\":"<<s.seen<<",\"fixed_point\":"<<s.fp<<",\"nogood\":"<<s.ng<<",\"bounded_search\":"<<s.search<<",\"open\":"<<s.open<<",\"class_nodes\":"<<s.groups<<",\"seconds\":"<<s.seconds<<'}';}
 o<<"],\"nogoods\":[";bool comma=false;for(auto&ng:e.nogoods){if(comma)o<<',';comma=true;o<<'[';bool c=false;for(auto f:ng){if(c)o<<',';c=true;o<<'['<<f.t<<','<<f.mask<<']';}o<<']';}
 o<<"],\"ng_checks\":"<<e.ngChecks<<",\"ng_hits\":"<<e.ngHits<<",\"minimization_reproofs\":"<<e.minCalls<<",\"bounded_nodes\":"<<e.searches<<",\"naming_steps\":"<<e.namingSteps<<",\"letter_steps\":"<<e.letterSteps<<",\"beam\":"<<(e.truncated?"true":"false")<<",\"frontier\":[";comma=false;for(auto&p:e.frontier){if(comma)o<<',';comma=true;arr(o,p);}o<<"],\"cursor\":"<<e.cursor<<",\"pending\":[";comma=false;for(auto&p:e.pending){if(comma)o<<',';comma=true;arr(o,p);}o<<"],\"leaf_prefixes\":[";comma=false;for(auto&p:e.leafPrefixes){if(comma)o<<',';comma=true;arr(o,p);}o<<"],\"survivors\":[";comma=false;for(auto&[p,keys]:e.survivors){if(comma)o<<',';comma=true;o<<"{\"prefix\":";arr(o,p);o<<",\"keys\":[";bool c=false;for(auto&k:keys){if(c)o<<',';c=true;o<<'"'<<k<<'"';}o<<"]}";}o<<"]";if(e.ans.status==1){o<<",\"full_key\":{";witness(o,e.ans);o<<'}';}o<<"}\n";
}
