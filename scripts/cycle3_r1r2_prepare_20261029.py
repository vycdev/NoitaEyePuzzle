"""Build the preregistered native variant from the preserved step-71 source."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=(root/'scripts/cycle3_propagation_solver_20261029.cpp').read_text()
s=s.replace('int N,A,B;', 'int order_v1=0,known_bodies=0,max_depth=0; unsigned long long candidate_tests=0;\narray<unsigned long long,L> first_nodes{}, first_legal{};\nint N,A,B;')
s=s.replace('s.kind[a]=0;branches++;','first_nodes[a]++;\n s.kind[a]=0;branches++;')
s=s.replace('if(legal(s,a)&&advance(s,b,t,a))return true;', 'if(legal(s,a)){first_legal[a]++;if(advance(s,b,t,a))return true;}')
# Each dfs transition is an event; separately report the action-variable depth.
s=s.replace('max_actions=max(max_actions,', 'max_depth=max(max_depth,(int)count_if(s.kind.begin(),s.kind.begin()+A,[](int k){return k>=0;}));\n max_actions=max(max_actions,')
pos=s.index('template<class T>void array_json')
v1=r'''
// V1 replays all reachable known prefixes to expose first-use frontiers.
// No action can be assigned using a path that crosses another unknown action.
bool propagate(State &s, vector<int>&front, int &reached){
 front.clear(); reached=0;
 for(int b=0;b<known_bodies;b++){
  iota(s.deck.begin(),s.deck.begin()+N,0);
  for(int t=0;t<(int)text[b].size();t++){
   int a=text[b][t];
   if(!bind(s,s.deck[s.read[a]],ct[b][t]))return false;
   reached++;
   if(s.kind[a]<0){if(find(front.begin(),front.end(),a)==front.end())front.push_back(a);break;}
   steps++;array<int,M>d;for(int p=0;p<N;p++)d[p]=s.deck[act(s,a,p)];s.deck=d;
  }
 }
 return true;
}
bool v1(State s){
 nodes++;if(seconds()>=cap){timeout_flag=true;return false;}
 int depth=count_if(s.kind.begin(),s.kind.begin()+A,[](int k){return k>=0;});
 max_depth=max(max_depth,depth);max_actions=max(max_actions,depth);
 vector<int>front;int reached;if(!propagate(s,front,reached))return false;
 max_events=max(max_events,reached);
 max_labels=max(max_labels,(int)count_if(s.label.begin(),s.label.begin()+N,[](int k){return k>=0;}));
 if(front.empty()){
  iota(s.deck.begin(),s.deck.begin()+N,0);
  return known_bodies==B?complete_reads(s,0):dfs(s,known_bodies,0);
 }
 // Count all immediate-propagation survivors. Most bound slots is the tie-break
 // (count after reachable-prefix binding); ascending letter is the last tie.
 int chosen=-1,best_bound=-1;vector<array<int,4>> best;
 for(int a:front){
  first_nodes[a]++;vector<array<int,4>> candidates;int bound=-1;
  auto trial=[&](int k,int x,int y,int z){
   candidate_tests++;if((candidate_tests&255)==0&&seconds()>=cap){timeout_flag=true;return;}
   State q=s;q.kind[a]=k;q.x[a]=x;q.y[a]=y;q.z[a]=z;
   if(!legal(q,a))return;
   vector<int>next;int r;if(propagate(q,next,r)){
    candidates.push_back({k,x,y,z});
    bound=max(bound,(int)count_if(q.label.begin(),q.label.begin()+N,[](int c){return c>=0;}));
   }
  };
  trial(0,0,0,0);
  for(int x=0;x<N&&!timeout_flag;x++)for(int y=x+1;y<N&&!timeout_flag;y++)for(int z=x+1;z<N&&!timeout_flag;z++)if(y!=z)trial(1,x,y,z);
  if(timeout_flag)return false;
  first_legal[a]+=candidates.size();
  if(candidates.empty())return false;
  if(chosen<0||candidates.size()<best.size()||(candidates.size()==best.size()&&(bound>best_bound||(bound==best_bound&&a<chosen)))){
   chosen=a;best_bound=bound;best=std::move(candidates);
  }
 }
 for(auto c:best){
  branches++;State q=s;q.kind[chosen]=c[0];q.x[chosen]=c[1];q.y[chosen]=c[2];q.z[chosen]=c[3];
  if(v1(q))return true;if(timeout_flag)return false;
 }
 return false;
}
'''
s=s[:pos]+v1+s[pos:]
s=s.replace('if(argc!=4)return 2;', 'if(argc!=4)return 2;order_v1=string(argv[3])=="V1";')
s=s.replace('dfs(s,0,0);double took=seconds();', 'known_bodies=0;for(const auto &p:text){if(any_of(p.begin(),p.end(),[](int a){return a<0;}))break;known_bodies++;}\n if(order_v1){if(any_of(s.read.begin(),s.read.begin()+A,[](int a){return a<0;}))return 6;v1(s);}else dfs(s,0,0);double took=seconds();')
s=s.replace('if(found){o<<', 'o<<",\\\"max_action_depth\\\":"<<max_depth<<",\\\"candidate_tests\\\":"<<candidate_tests<<",\\\"first_use_nodes\\\":";array_json(o,first_nodes,A);o<<",\\\"first_use_candidates\\\":";array_json(o,first_legal,A);\n if(found){o<<')
s=s.replace('State solution;', 'State solution; array<unsigned long long,L> initial_domains{};')
s=s.replace('known_bodies=0;for(const auto &p:text)', 'for(int a=0;a<A;a++)if(s.read[a]>=0){State q=s;q.kind[a]=0;if(legal(q,a))initial_domains[a]++;q.kind[a]=1;for(int x=0;x<N;x++)for(int y=x+1;y<N;y++)for(int z=x+1;z<N;z++)if(y!=z){q.x[a]=x;q.y[a]=y;q.z[a]=z;if(legal(q,a))initial_domains[a]++;}}\n known_bodies=0;for(const auto &p:text)')
s=s.replace('if(found){o<<', 'o<<",\\\"initial_legal_domains\\\":";array_json(o,initial_domains,A);\n if(found){o<<')
(root/'scripts/cycle3_r1r2_solver_20261029.cpp').write_text(s)
