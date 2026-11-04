"""Copy the frozen form consumer; add a serial no-branch root mode only."""
from sc1034_common import *
s=(ROOT/'scripts/sf1026_relation.cpp').read_text()
s=s.replace('constexpr int NN=83,BB=9,LL=150;','''constexpr int NN=83,BB=9,LL=150;
// Step1034 no-language root census. No speculative S/J forest or DFS is called.
vector<int> root_survivors;
vector<array<int,4>> root_deaths; // keyword pair ID, body, zero-based position, reason
uint64_t root_completed=0;
''')
needle='void keyword(int k){'
insert=r'''
void census_root(State s){
 int id=w[0]*base+w[1];
 auto dead=[&](int b,int t,int reason){root_deaths.push_back({id,b,t,reason});};
 if(fault==4){dead(0,0,7);return;}
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int t=s.t[b],y=ct[b][t],a=t<(int)crib[b].size()?crib[b][t]:-1;
   if(a<0){
    if(s.q[y]<0)break;
    int p=0;while(p<N&&s.d[b][p]!=s.q[y])p++;
    if(p==N||readletter[p]<0){dead(b,t,1);return;}a=readletter[p];
   }
   if(!bind(s,y,int(s.d[b][readsite[a]]))){dead(b,t,2);return;}
   advance(s,b,a);
   if(!relations(s)){dead(b,t,3);return;}change=true;
  }
 }
 // The original numeric MRV domain intersection is a necessary condition.
 // It is checked without assigning any frontier or entering a search branch.
 bool seen[NN]={};bool done=true;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  done=false;int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   bool here[NN]={};for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]<0||crib[c][s.t[c]]==a){int p=s.d[c][readsite[a]];if(s.iq[p]<0)here[p]=true;}
   for(int p=0;p<N;p++)allowed[p]=allowed[p]&&here[p];
  }
  if(none_of(allowed,allowed+N,[](bool v){return v;})){dead(b,s.t[b],4);return;}
 }
 root_survivors.push_back(id);if(done)root_completed++;
}
'''
s=s.replace(needle,insert+needle)
s=s.replace('if(trace_mode){discrepancy=N;dfs(s);}', '''#if ROOT_CENSUS1034
 census_root(s);return;
 #endif
 if(trace_mode){discrepancy=N;dfs(s);}''')
s=s.replace('cout<<"{\\"summary\\":true,', '''cout<<"{\\"root_census\\":true,\\"language_evaluations\\":0,\\"root_completed\\":"<<root_completed<<",\\"survivor_ids\\":[";
 for(int i=0;i<(int)root_survivors.size();i++)cout<<(i?",":"")<<root_survivors[i];
 cout<<"],\\"first_contradictions\\":[";
 for(int i=0;i<(int)root_deaths.size();i++){cout<<(i?",":"")<<"[";for(int j=0;j<4;j++)cout<<(j?",":"")<<root_deaths[i][j];cout<<"]";}
 cout<<"],\\"summary\\":true,''')
p=ROOT/'scripts/sc1034_roots.cpp';p.write_text(s)
subprocess.run(['clang++','-O3','-std=c++17','-DROOT_CENSUS1034=1',str(p),'-o',str(G/'root_engine')],check=True)
write(R/'ROOTMODE_BUILD1034.json',dict(source=pin(p),binary=pin(G/'root_engine'),parent_source=pin(ROOT/'scripts/sf1026_relation.cpp'),compile='clang++ -O3 -std=c++17 -DROOT_CENSUS1034=1 scripts/sc1034_roots.cpp -o results/skeleton_census_1034_20261105/generated/root_engine',language=False,naming_branches=False,speculative_S_J=False,definition='For each keyword, repeatedly consume literal letters and already named cards in body order, requiring injective shared naming and the unchanged form/fork/transport relations; then test every simultaneous frontier intersection for nonemptiness without assigning it. No guessed blank letter or name. Survivors are necessary-only, never asserted complete.',contradiction_schema=['keyword_id=u*A+v','body_zero_based','position_zero_based','reason:1nonreader,2binding,3form_fork_transport,4empty_frontier,7injected_unsound'],deadline_seconds=3000))
clock('rootmode_built')
