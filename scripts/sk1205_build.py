"""Pinned OLD/HOSTVAR search plus exact plaintext equality propagation."""
from sk1205_common import *
def build():
 for host,source,header,N in [('m16','m6e1202_old','m6e1202_afhost',27),('host','hv1201_solver','hv1201_afhost',30)]:
  s=(ROOT/f'scripts/{source}.cpp').read_text().replace(header+'.cpp','sk1205_'+host+'_afhost.cpp')
  # Keep the exact original order, domains and eight local-support passes.
  # Equalities only intersect domains; their assigned values enter the memo key.
  anchor=' unordered_set<string> dead;'
  insert=r'''
 vector<vector<pair<int,int>>> tieInput;
 vector<vector<int>> tieGroups;
 void prepareTies(){
  tieGroups.clear();vector<int> parent(cells.size());iota(parent.begin(),parent.end(),0);
  function<int(int)> root=[&](int z){return parent[z]==z?z:parent[z]=root(parent[z]);};
  for(auto& cl:tieInput){int first=-1;for(auto cell:cl){auto it=find(cells.begin(),cells.end(),cell);if(it==cells.end())continue;int z=it-cells.begin();if(first<0)first=z;else parent[root(z)]=root(first);}}
  vector<vector<int>> gg(cells.size());for(int z=0;z<(int)cells.size();z++)gg[root(z)].push_back(z);for(auto&g:gg)if(g.size()>1)tieGroups.push_back(g);
 }
 bool tieReduce(int idx,vector<unsigned>&ad,bool&changed){
  for(auto&cl:tieGroups){unsigned mask=(1u<<A)-1;for(int z:cl)mask&=(z<idx?1u<<letters[z]:ad[z]);if(!mask)return false;for(int z:cl)if(z>=idx&&ad[z]!=mask){ad[z]=mask;changed=true;}}
  return true;
 }
 string tieSignature(int idx){string x;for(auto&cl:tieGroups){int a=-1;for(int z:cl)if(z<idx){a=letters[z];break;}x.push_back(char(a+1));}return x;}
 bool tieLeaf(){for(auto&cl:tieGroups)for(int z:cl)if(letters[z]!=letters[cl[0]])return false;return true;}
'''
  s=s.replace(anchor,insert+anchor)
  s=s.replace('bool changed=false;if(!singleton(d))return false;', 'bool changed=false;if(!tieReduce(idx,ad,changed))return false;if(!singleton(d))return false;')
  s=s.replace('   if(!changed)break;', '   if(!tieReduce(idx,ad,changed))return false;\n   if(!changed)break;')
  # The original memo does not retain prefix letters. Cross-prefix ties need
  # their assigned class labels in addition to original naming/tau domains.
  s=s.replace('return s;\n }\n bool dfs', 'if(!tieGroups.empty())s+=tieSignature(idx);return s;\n }\n bool dfs')
  s=s.replace('if(idx==(int)cells.size()){','if(idx==(int)cells.size()){\n   if(!tieLeaf())return false;')
  s=s.replace('letters.resize(cells.size());dead.clear();','letters.resize(cells.size());prepareTies();dead.clear();')
  # Per-call ties are appended after the pinned native input fields.
  s=s.replace('if(!in)return 3;', '''if(!in)return 3;
 int ng;if(!(in>>ng))return 5;for(int g=0;g<ng;g++){int n;if(!(in>>n)||n<2)return 6;vector<pair<int,int>>cl;for(int z=0;z<n;z++){int b,t;in>>b>>t;cl.emplace_back(b,t);}en.tieInput.push_back(cl);}if(!in)return 7;''')
  if host=='host':
   s=s.replace(' long branches=0,',' long maxDepth=0;chrono::steady_clock::time_point lastProgress{};\n long branches=0,')
   s=s.replace('  if((++branches&255)==0)check();','''  maxDepth=max(maxDepth,(long)idx);
  if((++branches&255)==0){check();auto now=chrono::steady_clock::now();if(now-lastProgress>chrono::seconds(10)){lastProgress=now;cerr<<"PROGRESS depth="<<maxDepth<<" nodes="<<nodes<<" branches="<<branches<<" globals="<<globals<<endl;}}''')
   s=s.replace('for(int pass=0;pass<8;pass++){','for(int pass=0;pass<8;pass++){check();')
   s=s.replace('out<<"}\\n";return 0;', 'out<<",\\\"max_depth\\\":"<<en.maxDepth;out<<"}\\n";return 0;')
  assert s.count('tieReduce(idx,ad,changed)')==2 and s.count('s+=tieSignature(idx)')==1
  (ROOT/f'scripts/sk1205_{host}.cpp').write_text(s)
  shutil.copyfile(ROOT/f'scripts/{header}.cpp',ROOT/f'scripts/sk1205_{host}_afhost.cpp')
 # Supervisor is pure, owns only its direct child, and has no historical paths.
 shutil.copyfile(ROOT/'scripts/m6e1202_limit.py',ROOT/'scripts/sk1205_limit.py')
if __name__=='__main__':build()
