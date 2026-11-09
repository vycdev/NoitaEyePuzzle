"""Lazy TC2 action-parameter branching, without complete action lists."""
from tk1234_common import *
CODE=r'''
 struct Decision{int kind,index,value;};std::vector<Decision> decisions;std::vector<std::vector<Decision>> learned;
 B& domain(const Decision&d){return (d.kind==0||d.kind==3)?proj[d.index/n][d.index%n]:(d.kind==1?x[d.index]:q[d.index]);}
 // kind3 means a row is nonidentity; other decision kinds are value equalities.
 bool learned_propagate(){bool change=true;while(change){change=false;for(auto&clause:learned){int open=0;Decision last{};bool satisfied=false;
  for(auto d:clause){B dom=domain(d);bool eqpossible=dom&bit(d.value),equal=dom==bit(d.value);bool truth=d.kind==3?!eqpossible:equal,lie=d.kind==3?equal:!eqpossible;if(lie){satisfied=true;break;}if(!truth){open++;last=d;if(open>1)break;}}
  if(satisfied||open>1)continue;if(!open)return false;B allowed=last.kind==3?bit(last.value):(full^bit(last.value));if(!put(domain(last),allowed,change))return false;
 }}return true;}
 void learn(){if(!decisions.empty()&&learned.size()<20000)learned.push_back(decisions);}
 struct Choice{int kind=-1,index=-1;B options=0;bool progressed=false;};
 Choice action_choice(int j){
  B required=0;bool done=true;for(int p=0;p<n;p++){done&=pop(proj[j][p])==1;if(!(proj[j][p]&bit(p)))required|=bit(p);}if(done)return {};
  int p=required?first(required):-1;bool known=p>=0;
  if(known)for(int k=0;k<p;k++)known&=proj[j][k]==bit(k);
  if(!known){B opts=0;bool lower_identity=true;for(int k=0;k<n&&lower_identity;k++){if(proj[j][k]&~bit(k))opts|=bit(k);lower_identity&=bool(proj[j][k]&bit(k));}if(lower_identity)opts|=bit(n);return {10,j,opts,false};}
  if(pop(proj[j][p])>1)return {0,j*n+p,proj[j][p],true};
  int q0=first(proj[j][p]);if(pop(proj[j][q0])>1)return {0,j*n+q0,proj[j][q0],true};
  if(first(proj[j][q0])==p){
   B other=required&~(bit(p)|bit(q0));int r=other?first(other):-1;bool known2=r>=0;
   if(known2)for(int k=0;k<r;k++)if(k!=p&&k!=q0)known2&=proj[j][k]==bit(k);
   if(!known2){B opts=0;bool lower_identity=true;for(int k=p+1;k<n&&lower_identity;k++)if(k!=q0){if(proj[j][k]&~bit(k))opts|=bit(k);lower_identity&=bool(proj[j][k]&bit(k));}return {11,j,opts,true};}
   if(pop(proj[j][r])>1)return {0,j*n+r,proj[j][r],true};
  }
  // Exact support projection usually completes the remaining 3-cycle/pair.
  int pbest=-1,count=999;for(int k=0;k<n;k++)if(pop(proj[j][k])>1&&pop(proj[j][k])<count){count=pop(proj[j][k]);pbest=k;}
  return pbest<0?Choice{}:Choice{0,j*n+pbest,proj[j][pbest],true};
 }
 bool assume(Decision d){bool changed=false;B allowed=d.kind==3?(full^bit(d.value)):bit(d.value);B before=domain(d);if(!put(domain(d),allowed,changed))return false;if(domain(d)!=before)decisions.push_back(d);return true;}
 bool canonical_unused(){
  if(enumerate||req.contains("fixed_T")||(req.contains("fixed_key")&&req["fixed_key"].contains("T")))return true;
  B possible=0;for(size_t id=1;id<x.size();id++)possible|=x[id];bool changed=false;
  for(int j=1;j<a;j++)if(!(possible&bit(j))){bool identity=true;for(int p=0;p<n;p++)identity&=bool(proj[j][p]&bit(p));if(identity)for(int p=0;p<n;p++)if(!put(proj[j][p],bit(p),changed))return false;}
  return !changed||propagate();
 }
 bool dfs(int depth,std::string path){nodes++;maxdepth=std::max(maxdepth,depth);if(stop())return false;
  if(!learned_propagate()||!propagate()||!canonical_unused()){if(!timed){failures++;learn();}return false;}
  VI frequency(a);for(auto&row:body)for(int id:row)if(pop(x[id])==1)frequency[first(x[id])]++;
  Choice chosen;double best=1e100;
  auto consider=[&](Choice c,double weight){int count=pop(c.options);if(c.kind>=0&&count>0){double score=double(count)/weight;if(score<best){best=score;chosen=c;}}};
  for(int j=1;j<a;j++){Choice c=action_choice(j);double weight=1.+std::log1p(double(frequency[j]));if(c.progressed)weight*=2;consider(c,weight);}
  for(size_t id=1;id<nd.size();id++)if(pop(x[id])>1)consider({1,int(id),x[id],false},1.);
  for(int y=0;y<n;y++)if(pop(q[y])>1)consider({2,y,q[y],false},1.);
  if(chosen.kind<0){bool ok=emit();if(!ok){failures++;learn();}return ok&&!enumerate;}
  size_t mark=trail.size(),decisionmark=decisions.size();auto old=len;VI choices;B opts=chosen.options;
  // Nonidentity is overwhelmingly common under the frozen uniform TC2 prior;
  // identity remains a complete final branch, not a deleted model member.
  while(opts){int v=first(opts);opts&=opts-1;choices.push_back(v);}
  if(chosen.kind==2&&req.contains("q_order")){VI order=req["q_order"][chosen.index].get<VI>();std::stable_sort(choices.begin(),choices.end(),[&](int u,int v){return std::find(order.begin(),order.end(),u)<std::find(order.begin(),order.end(),v);});}
  for(int v:choices){bool ok=true;
   if(chosen.kind<3)ok=assume({chosen.kind,chosen.index,v});
   else{
    int j=chosen.index,p=-1,q0=-1;
    if(chosen.kind==11){B required=0;for(int k=0;k<n;k++)if(!(proj[j][k]&bit(k)))required|=bit(k);p=first(required);q0=first(proj[j][p]);}
    for(int k=0;k<(v==n?n:v)&&ok;k++)if(k!=p&&k!=q0)ok=assume({0,j*n+k,k});
    if(ok&&v<n)ok=assume({3,j*n+v,v});
   }
   if(ok&&dfs(depth+1,""))return true;
   decisions.resize(decisionmark);restore(mark,old);if(timed)return false;
  }learn();return false;
 }
'''
def build():
    assert (R/'STAGE2_1234.json').exists()
    clock('lazy_parameter_build',True);s=(ROOT/'scripts/tk1234_native.cpp').read_text();assert sha(s.encode())==read(R/'BUILD1234.json')['source']['sha256'];start=s.index(' struct Decision{');end=s.index(' void sample_tree()',start);s=s[:start]+CODE+s[end:];s=s.replace('#include <algorithm>','#include <algorithm>\n#include <cmath>');p=ROOT/'scripts/tk1234_nativeparam.cpp';p.write_text(s)
    cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(G/'include'),'-I',str(ROOT/'scripts'),str(p),'-o',str(G/'nativeparam')];tick=time.monotonic();subprocess.run(cmd,check=True,timeout=90)
    dump('BUILD_PARAM1234',dict(utc=utc(),seconds=time.monotonic()-tick,source=pin(p),binary=pin(G/'nativeparam'),command=cmd,rule='Branch on the first moved site, its successor, cycle closure or the second swap. All choices are generated from current row supports; no5.6million-action list. Nonidentity row literals join shared learned clauses. Unused unknown action entries may use legal identity completion, with complete-key enumeration and supplied actions exempt.'))
if __name__=='__main__':build()
