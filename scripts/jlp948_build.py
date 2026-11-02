"""Deterministic owned patch of pinned P874/920; preserves original core."""
from pathlib import Path
P=Path(__file__).resolve().parents[1];src=(P/'results/joint_pairs_20261102/joint920.cpp').read_text()
s=src.replace('#include <tuple>','#include <tuple>\n#include <functional>')
s=s.replace(' vector<int> bank,deck,',' bool lprop=true; vector<pair<int,Mask>> labeldomtrail; uint64_t labelpathcuts=0,hallcuts=0; vector<Mask> rootbefore,rootafter;\n vector<int> bank,deck,')
pos=s.index(' bool infer(){')
s=s[:pos]+''' bool lcut(int c,Mask m,bool hall=false){
  Mask v=labeldom[c]&m;if(!v)return false;
  if(v!=labeldom[c]){auto delta=__builtin_popcountll((uint64_t)(v^labeldom[c]))+__builtin_popcountll((uint64_t)((v^labeldom[c])>>64));
   if(hall)hallcuts+=delta;else labelpathcuts+=delta;
   labeldomtrail.push_back({c,labeldom[c]});labeldom[c]=v;
  }return true;
 }
 bool matching(vector<int>&matched){
  matched.assign(N,-1);vector<int> owner(N,-1);
  function<bool(int,vector<int>&)> augment=[&](int c,vector<int>&seen){
   Mask m=labeldom[c];while(m){int p=first(m);m&=m-1;if(seen[p])continue;seen[p]=1;
    if(owner[p]<0||augment(owner[p],seen)){owner[p]=c;matched[c]=p;return true;}}
   return false;
  };
  for(int c=0;c<N;c++){vector<int>seen(N,0);if(!augment(c,seen))return false;}return true;
 }
 bool alldiff(){
  Mask occupied=0;vector<int> assigned(N,-1);
  for(int p=0;p<N;p++)if(deck[p]>=0){int c=deck[p];if(c>=N||assigned[c]>=0)return false;assigned[c]=p;occupied|=bit(p);}
  for(int c=0;c<N;c++)if(!lcut(c,assigned[c]>=0?bit(assigned[c]):allmask^occupied,true))return false;
  vector<int>matched;if(!matching(matched))return false;
  // Balanced perfect matching: unmatched c->p edges are supported exactly
  // when they lie in an alternating directed cycle (same SCC).
  vector<vector<int>> g(2*N);for(int c=0;c<N;c++){Mask m=labeldom[c];while(m){int p=first(m);m&=m-1;
   if(matched[c]==p)g[N+p].push_back(c);else g[c].push_back(N+p);}}
  vector<int>idx(2*N,-1),low(2*N),stack,on(2*N,0),comp(2*N);int tick=0,ncomp=0;
  function<void(int)>visit=[&](int v){idx[v]=low[v]=tick++;stack.push_back(v);on[v]=1;
   for(int w:g[v]){if(idx[w]<0){visit(w);low[v]=min(low[v],low[w]);}else if(on[w])low[v]=min(low[v],idx[w]);}
   if(low[v]==idx[v]){while(true){int w=stack.back();stack.pop_back();on[w]=0;comp[w]=ncomp;if(w==v)break;}ncomp++;}};
  for(int v=0;v<2*N;v++)if(idx[v]<0)visit(v);
  for(int c=0;c<N;c++){Mask keep=bit(matched[c]),m=labeldom[c];while(m){int p=first(m);m&=m-1;if(comp[c]==comp[N+p])keep|=bit(p);}
   if(!lcut(c,keep,true))return false;}
  return true;
 }
''' + s[pos:]
s=s.replace('    for(int t=0;t+1<len;t++)if(acts[t]>=0){','    if(lprop&&!lcut(c,v[0]))return false;\n    for(int t=0;t+1<len;t++)if(acts[t]>=0){')
s=s.replace('  // Reciprocal domains, assigned-image restrictions and singleton assignment.','  if(lprop&&!alldiff())return false;\n  // Reciprocal domains, assigned-image restrictions and singleton assignment.')
s=s.replace('size_t d=domtrail.size(),t=trail.size();if(!paths())return -1;','size_t d=domtrail.size(),t=trail.size(),ld=labeldomtrail.size();if(!paths())return -1;')
s=s.replace('if(domtrail.size()==d&&trail.size()==t)return state;','if(domtrail.size()==d&&trail.size()==t&&labeldomtrail.size()==ld)return state;')
s=s.replace('int ix=0;for(int &c:solutionD)if(c<0)c=unused[ix++];','int ix=0;if(lprop){vector<int>mt;if(!matching(mt))return false;solutionD.assign(N,-1);for(int c=0;c<N;c++)solutionD[mt[c]]=c;}else for(int &c:solutionD)if(c<0)c=unused[ix++];')
s=s.replace('lm=labeltrail.size();','lm=labeltrail.size(),ldm=labeldomtrail.size();')
s=s.replace('undo(mark,eventmark);unlabel(lm);while(domtrail.size()>dm)','undo(mark,eventmark);unlabel(lm);while(labeldomtrail.size()>ldm){auto x=labeldomtrail.back();labeldomtrail.pop_back();labeldom[x.first]=x.second;}while(domtrail.size()>dm)')
s=s.replace('Query q;int state=propagate(q);','if(depth==0)rootbefore=labeldom;Query q;int state=propagate(q);if(depth==0)rootafter=labeldom;')
s=s.replace('<<",\\"eqhash\\":\\""','<<",\\"label_path_cuts\\":"<<labelpathcuts<<",\\"hall_cuts\\":"<<hallcuts<<",\\"eqhash\\":\\""')
s=s.replace('if(enumerate)for(size_t j=0;j<allT.size();j++)','if(enumerate)for(size_t j=0;j<allT.size();j++)')
s=s.replace('o<<"]}\\n";','o<<"],\\"root_domains_before\\":[";for(size_t c=0;c<rootbefore.size();c++){if(c)o<<",";o<<"[";Mask m=rootbefore[c];bool sep=false;while(m){int p=first(m);m&=m-1;if(sep)o<<",";sep=true;o<<p;}o<<"]";}o<<"],\\"root_domains_after\\":[";for(size_t c=0;c<rootafter.size();c++){if(c)o<<",";o<<"[";Mask m=rootafter[c];bool sep=false;while(m){int p=first(m);m&=m-1;if(sep)o<<",";sep=true;o<<p;}o<<"]";}o<<"]}\\n";')
s=s.replace('s.readinput(argv[1]);','s.readinput(argv[1]);s.lprop=getenv("JLP948_DISABLE")==nullptr;')
(P/'scripts/jlp948_native.cpp').write_text(s)
