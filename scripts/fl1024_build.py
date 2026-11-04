"""Build independent task-owned variants before exposing any controls."""
from fl1024_common import *
def main():
 clock('stage1_build_start');s=(ROOT/'scripts/fr1022_relation.cpp').read_text();inc=(ROOT/'scripts/fl1024_language.inc').read_text()
 s=s.replace('void emit(State s){','set<vector<int>> emitted;\nvoid emit(State s){')
 s=s.replace('void dfs(State s){',inc+'\nvoid dfs(State s,int used){')
 s=s.replace('if(PRUNE_J&&!joint_bound(s))return;','if(PRUNE_J&&!joint_bound(s))return;\n if(SUFFIX_S&&!suffix_bound(s))return;')
 s=s.replace('if(done){emit(s);return;}','if(done){if(!LANG_L||phase==0||used==discrepancy||trace_mode)emit(s);return;}')
 old='for(int p:bestsites){State child=s;if(bind(child,besty,p)){branches++;dfs(child);}if(stopped||limited)return;}'
 new='''if(LANG_L)bestsites=language_order(s,besty,bestsites);
 if(trace_mode){int r=0;while(r<(int)bestsites.size()&&bestsites[r]!=truthq[besty])r++;if(r==(int)bestsites.size())exit(31);
 cout<<"{\\\"trace\\\":true,\\\"named\\\":"<<count_if(s.q,s.q+N,[](int p){return p>=0;})<<",\\\"label\\\":"<<besty<<",\\\"rank\\\":"<<r+1<<",\\\"choices\\\":"<<bestsites.size()<<",\\\"positions\\\":[";for(int b=0;b<B;b++)cout<<(b?",":"")<<s.t[b];cout<<"]}\\n";
 State child=s;bind(child,besty,bestsites[r]);dfs(child,used+(r>0));return;}
 for(int i=0;i<(int)bestsites.size();i++){int cost=LANG_L&&phase==1&&i>0;
 if(LANG_L&&phase==1&&used+cost>discrepancy){budget_cut=true;continue;}
 int p=bestsites[i];State child=s;if(bind(child,besty,p)){branches++;dfs(child,used+cost);}if(stopped||limited)return;}'''
 assert old in s;s=s.replace(old,new)
 s=s.replace('if(stopped||limited)return;\n if(k<4)', 'if(stopped||limited||phase_expired)return;\n if(LANG_L&&phase==0&&seconds()>=anneal_end){phase_expired=true;return;}\n if(k<4)')
 s=s.replace('dfs(s);\n}', '''if(trace_mode){discrepancy=N;dfs(s);}
 else if(LANG_L&&phase==0)anneal(s);
 else if(LANG_L){for(int d=0;d<=N;d++){discrepancy=d;budget_cut=false;dfs(s);if(stopped||limited)break;completed_discrepancy=d;if(!budget_cut)break;}}
 else dfs(s);
}''')
 # Emission signatures suppress only duplicates from annealing/LDS; original
 # unused-card enumeration and all legal keys stay unchanged.
 s=s.replace('hits++;legalwords.insert', '''vector<int> signature(w,w+4);for(int y=0;y<N;y++)signature.push_back(s.q[y]);if(!emitted.insert(signature).second)continue;
  hits++;legalwords.insert''')
 s=s.replace('cout<<"{\\\"w\\\":[";', 'cout<<"{\\\"seconds_at_emit\\\":"<<seconds()<<",\\\"nodes_at_emit\\\":"<<nodes<<",\\\"w\\\":[";')
 s=s.replace('if(argc>2)return 4;', 'if(argc>3)return 4;').replace('if(argc==2){','if(argc>=2){')
 s=s.replace('started=chrono::steady_clock::now();keyword(0);', '''powers[0]=1;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=n==1?0:offsets[n-1]+powers[n-1];}
 if(argc==3&&string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);if(language.size()!=offsets[5]+powers[5])return 10;}
 if(fault==6){trace_mode=1;for(int y=0;y<N;y++)cin>>truthq[y];fault=0;}
 started=chrono::steady_clock::now();
 if(LANG_L&&!trace_mode){phase=0;anneal_end=cap/5;keyword(0);phase=1;phase_expired=false;}
 if(!limited&&!stopped)keyword(0);''')
 s=s.replace('<<jstored<<"}\\n";', '<<jstored<<",\\\"suffix_checks\\\":"<<suffix_checks<<",\\\"suffix_prunes\\\":"<<suffix_prunes<<",\\\"suffix_steps\\\":"<<suffix_steps<<",\\\"suffix_unknown\\\":"<<suffix_unknown<<",\\\"evaluations\\\":"<<evaluations<<",\\\"completed_discrepancy\\\":"<<completed_discrepancy<<",\\\"active_discrepancy\\\":"<<discrepancy<<"}\\n";')
 p=ROOT/'scripts/fl1024_relation.cpp';assert not (R/'CONTROLS1024.json').exists();p.write_text(s);rows=[]
 for v,l,suf in [('L',1,0),('S',0,1),('LS',1,1)]:
  subprocess.run(['clang++','-O3','-std=c++17','-DPRUNE_J=1','-DPRUNE_R=0',f'-DLANG_L={l}',f'-DSUFFIX_S={suf}',str(p),'-o',str(G/f'engine_{v}')],check=True)
  rows.append(dict(variant=v,language=bool(l),suffix=bool(suf),binary_sha256=sha(G/f'engine_{v}')))
 write(R/'BUILD1024.json',dict(source_sha256=sha(p),generator_sha256=sha(ROOT/'scripts/fl1024_build.py'),include_sha256=sha(ROOT/'scripts/fl1024_language.inc'),variants=rows,base_J_sha256=sha(ROOT/'scripts/fr1022_relation.cpp'),suffix_transition_allowance=32768,anneal_lds_shares=[1,4],language_source='1019P1; global serial ANNEAL stage then model-ordered exact LDS; no H_SEED preference',random_seed=1024100000));clock('stage1_build_done')
if __name__=='__main__':main()
