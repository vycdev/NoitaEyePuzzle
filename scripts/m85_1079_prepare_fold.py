"""Owned copy and exact repeated-prefix PGL normalization engineering."""
from m85_1079_common import *
header=(ROOT/'scripts/fm1077_recipe.hpp').read_text().replace('Step1077 owned recipe copy','Step1079 owned read-only recipe copy')
(ROOT/'scripts/m85_1079_fold_recipe.hpp').write_text(header)
s=(ROOT/'scripts/fm1077_affine_v3.cpp').read_text().replace('#include "fm1077_recipe.hpp"','#include "m85_1079_fold_recipe.hpp"\n#include <map>')
s=s.replace('string name=argv[1];uint64_t','string name=argv[1];if(name!="FOLDMOB")return 2;uint64_t')
s=s.replace('struct Canon{int key,state;array<int,3>plain;};vector<Canon>canon;','struct Canon{int key,state;vector<int>plain;};map<vector<int>,vector<Canon>>canonCache;')
a=s.index('   for(uint64_t key=0;key<hi;key++){int state=key;array<int,3>a;');b=s.index('   foldPerms.swap(perms);',a);s=s[:a]+s[b:]
a=s.index(' if(name=="FOLDMOB"&&ct[0].size()>=3');b=s.index(' if(groupFast){auto pt=ct;',a)
block=''' // Normalize the first prefix containing three distinct active labels.
 // Earlier positions may repeat, or be the fixed marker82. A projectivity
 // is fixed uniquely by those three anchors, irrespective of adjacency.
 if(name=="FOLDMOB"){
  vector<int>anchors;int K=0;for(int y:ct[0]){K++;if(y<82&&find(anchors.begin(),anchors.end(),y)==anchors.end())anchors.push_back(y);if(anchors.size()==3)break;}
  if(anchors.size()==3){
   int ty=foldIndex[(anchors[0]*82+anchors[1])*82+anchors[2]];Perm invTy;for(int j=0;j<83;j++)invTy[foldPerms[ty][j]]=j;auto normalized=ct;for(auto&r:normalized)for(int&y:r)y=invTy[y];vector<int>pattern(normalized[0].begin(),normalized[0].begin()+K);
   auto it=canonCache.find(pattern);if(it==canonCache.end()){
    vector<Canon>entries;
    for(uint64_t key=0;key<hi;key++){if((key&4095)==0&&expired()){timed=true;break;}int state=key;vector<int>plain;bool ok=true;for(int y:pattern){int a=reads[state][y];if(a<0){ok=false;break;}plain.push_back(a);state=transition[state][a%3];}if(ok)entries.push_back({int(key),state,plain});}
    if(timed)break;it=canonCache.emplace(pattern,move(entries)).first;
   }
   const auto&canon=it->second;auto pt=ct;
   for(size_t ci=0;ci<canon.size();ci++){if((ci&4095)==0&&expired()){timed=true;break;}tried++;const auto&c=canon[ci];bool ok=true;for(int j=0;j<K;j++)pt[0][j]=c.plain[j];
    for(int b=0;b<B&&ok;b++){int state=b==0?c.state:c.key;for(size_t t=b==0?K:0;t<normalized[b].size();t++){int a=reads[state][normalized[b][t]];if(a<0){ok=false;break;}pt[b][t]=a;state=transition[state][a%3];}}
    if(ok){const auto&p=foldPerms[c.key];const auto&Ty=foldPerms[ty];int key=foldIndex[(Ty[p[0]]*82+Ty[p[1]])*82+Ty[p[81]]];legal++;witnesses.push_back({uint64_t(key),pt});maps.push_back({aa,bb});if(witnesses.size()>=limit){overflow=true;break;}}
   }
   if(!timed&&!overflow)mapDone++;continue;
  }
 }
'''
s=s[:a]+block+s[b:]
s='// Step1079: first-three-distinct-active-label prefix normalization, including repeats.\n'+s
(ROOT/'scripts/m85_1079_fold.cpp').write_text(s)
# Separate Python physical encoder for qualification/grades, never inverse search.
tree=ast.parse((ROOT/'scripts/fm1077_m82_recipes.py').read_text());names={'catalogue','permutation_parity','permutation_unrank','wreath_element','wreath_generators','gf_add','gf_mul','gf_power','other_recipe'}
body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names]
text='from m85_1079_common import *\nimport functools\n'+ast.unparse(ast.Module(body=body,type_ignores=[]))+'\n'
text+='''
gf_mul=functools.lru_cache(None)(gf_mul)
gf_power=functools.lru_cache(None)(gf_power)
other_recipe=functools.lru_cache(32)(other_recipe)
def forward(key,text,sigma=None):
 reset,actions,bank=other_recipe('FOLDMOB',key);out=[]
 if sigma is None:sigma=list(range(83))
 for row in text:
  deck=list(reset);cy=[]
  for a in row:
   cy.append(sigma[deck[bank[a]]]);deck=[deck[x]for x in actions[a]]
  out.append(cy)
 return out
'''
(ROOT/'scripts/m85_1079_fold_model.py').write_text(text)
print('Owned FOLD sources prepared; no numerical call or plant.')
