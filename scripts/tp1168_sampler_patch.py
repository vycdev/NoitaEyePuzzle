"""Add synthetic-only fixed-tree Knuth diagnostics before the final control replay."""
from tp1168_common import *
def patch(source):
    s=source.read_text();assert 'void sample_tree()' not in s
    s=s.replace('#include <numeric>','#include <numeric>\n#include <random>')
    s=s.replace('J progress;', 'J progress;J samples=J::array();')
    s=s.replace('{"nogoods",nogoods.size()}', '{"nogoods",nogoods.size()},{"Knuth_samples",samples}')
    method=r'''
 void sample_tree(){
  std::mt19937_64 rng(req.value("sampling_seed",1168));int wanted=req.value("knuth_samples",16);
  if(!propagate())return;size_t rootmark=trail.size();auto rootlen=len;
  for(int draw=0;draw<wanted&&!timed;draw++){
   long double weight=1,estimate=1;int depth=0;bool complete=false;std::vector<size_t> arities;
   while(!stop()){
    nodes++;if(!propagate()){complete=!timed;break;}horizons();int kind=-1,index=-1;size_t best=SIZE_MAX;
    auto consider=[&](size_t count,int k,int i){if(count>1&&count<best){best=count;kind=k;index=i;}};
    for(int j=0;j<a;j++)consider(len[j],0,j);for(size_t id=1;id<nd.size();id++)consider(pop(x[id]),1,id);for(int y=0;y<n;y++)consider(pop(q[y]),2,y);
    if(kind<0){complete=true;break;}
    size_t arity=kind==0&&len[index]>32?2:best;arities.push_back(arity);weight*=arity;estimate+=weight;depth++;
    if(kind==0){size_t count=len[index];std::sort(act[index].begin(),act[index].begin()+count);if(count>32){size_t mid=count/2;if(rng()%2){std::rotate(act[index].begin(),act[index].begin()+mid,act[index].begin()+count);len[index]=count-mid;}else len[index]=mid;}else{size_t pick=rng()%count;std::swap(act[index][0],act[index][pick]);len[index]=1;}dirty[index]=true;
    }else{B&var=kind==1?x[index]:q[index];B opts=var;size_t pick=rng()%arity;while(pick--)opts&=opts-1;bool changed=false;put(var,bit(first(opts)),changed);}
   }
   samples.push_back(J{{"draw",draw},{"complete_root_to_leaf",complete},{"depth",depth},{"arities",arities},{"log10_node_estimate_or_truncated_partial",double(log10l(estimate))},{"tree","Canonical sorted endpoint subsets, MRV over action/cell/name; exact binary action split above32; uniform chosen child. This diagnostic tree is fixed by the root packet and ordered sets; not an unbiased completion-time estimate for differently ordered production traversal."}});
   restore(rootmark,rootlen);checkpoint("synthetic_Knuth_sampling");if(timed)break;
  }
 }
'''
    oldh='for(size_t b=0;b<h.size();b++)besth[b]=std::max(besth[b],h[b]);'
    newh=r'''bool improved=false;for(size_t b=0;b<h.size();b++)improved|=h[b]>besth[b];
  if(improved){
   VI owner(n,-1);std::function<bool(int,B&)> augment=[&](int y,B&seen){B opts=q[y]&~seen;while(opts){int v=first(opts);opts&=opts-1;seen|=bit(v);if(owner[v]<0||augment(owner[v],seen)){owner[v]=y;return true;}}return false;};for(int y=0;y<n;y++){B seen=0;if(!augment(y,seen))throw std::runtime_error("prefix naming matching");}
   VI naming(n);for(int v=0;v<n;v++)naming[owner[v]]=v;VV T(a,VI(n));for(int j=0;j<a;j++){Cand c=unpack(act[j][0]);for(int p=0;p<n;p++)T[j][p]=value(c,p);}
   if(prefixes.empty())for(size_t b=0;b<h.size();b++)prefixes.push_back(nullptr);
   for(size_t b=0;b<h.size();b++)if(h[b]>besth[b]){VI pt;for(int t=0;t<h[b];t++)pt.push_back(first(x[body[b][t]]));VI target(ct[b].begin(),ct[b].begin()+h[b]);prefixes[b]=J{{"body",b},{"horizon",h[b]},{"T",T},{"q",naming},{"plaintext",VV{pt}},{"ciphertext",VV{target}},{"scope","One physically replayable legal-key prefix, separately selected for this body; not a full packet witness."}};besth[b]=h[b];}
   std::ofstream(output+".prefixes.json")<<prefixes.dump(2)<<"\n";
  }'''
    assert oldh in s;s=s.replace(oldh,newh).replace('J samples=J::array();','J samples=J::array();J prefixes=J::array();')

    s=s.replace(' void run(){',method+'\n void run(){')
    old='else{dfs(0,"");if(timed){status="CAPPED";reason="NATIVE_SEARCH_CAP";}else{status=keys.empty()?"UNSAT":"SAT";reason=keys.empty()?"EXHAUSTED_NATIVE_CARD_PATH_TREE":"COMPLETE_PHYSICAL_REPLAY";complete=enumerate||keys.empty();}}'
    new='else if(req.value("knuth_samples",0)>0){sample_tree();status=timed?"CAPPED":"SAMPLED";reason="SYNTHETIC_KNUTH_DIAGNOSTIC_ONLY";}'+old
    assert old in s;s=s.replace(old,new);source.write_text(s)
if __name__=='__main__':patch(ROOT/'scripts/tp1168_native.cpp')
