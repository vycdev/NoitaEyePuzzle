from cg1027_common import *
s=(ROOT/'scripts/lfn981_engine.cpp').read_text()
# Instrument a task-owned reference copy; its search statements are unchanged.
trace='''
uint64_t stream_hash=1469598103934665603ULL;bool tracing=false;
void trace_state(const State&s){if(!tracing)return;auto add=[](uint64_t x){stream_hash^=x;stream_hash*=1099511628211ULL;};for(int k=0;k<4;k++)add(w[k]);for(int y=0;y<N;y++)add(s.q[y]+1);for(int b=0;b<B;b++){add(s.t[b]);for(int p=0;p<N;p++)add(s.d[b][p]);}}
'''
# Definitions inserted after globals, before seconds().
s=s.replace('double seconds(){',trace+'double seconds(){').replace(' nodes++;if',' trace_state(s);nodes++;if')
s=s.replace('int main(){','int main(int argc,char**argv){\n tracing=argc>1;')
s=s.replace('<<seconds()<<"}\\n"','<<seconds()<<",\\\"stream_hash\\\":"<<stream_hash<<"}\\n"')
(ROOT/'scripts/cg1027_reference.cpp').write_text(s)
s=s.replace('#include <vector>','#include <vector>\n#include <fstream>\n#include <cmath>\n#include <string>')
s=s.replace('uint64_t stream_hash=', '''int arm=0,discrepancy_budget=0;bool budget_cut=false,keyword_named=false;
uint64_t language_evaluations=0,naming_keywords=0,roots_after_prefix=0,roots_after_propagation=0,physical_finishes=0;
vector<float> language;uint64_t powers[6]{},offsets[6]{};
uint64_t stream_hash=''')
s=s.replace('void emit(State s){','''// Independent exact full physical finish using complete card positions.
bool physical_finish(const State&s){
 physical_finishes++;
 for(int b=0;b<B;b++){
  int pos[NN];for(int y=0;y<N;y++)pos[y]=s.q[y];
  for(int t=0;t<(int)ct[b].size();t++){
   int a=s.text[b][t];if(a<0||a>=A||pos[ct[b][t]]!=3*a)return false;
   if(t<(int)crib[b].size()&&a!=crib[b][t])return false;
   int dest[NN];for(int p=0;p<N;p++)dest[pull[a][w[a%4]][p]]=p;
   for(int y=0;y<N;y++)pos[y]=dest[pos[y]];
  }
 }return true;
}
void emit(State s){''')
s=s.replace('  hits++;legalwords.insert', '''  if(!physical_finish(s))continue;
  // Injected fault: a language score must never become an acceptance gate.
  if(fault==5 && !language.empty() && language[0]<0)continue;
  hits++;legalwords.insert''')
s=s.replace('void dfs(State s){','''double branch_score(const State&s,int y,int p){
 language_evaluations++;int b=0;while(b<B&&(s.t[b]>=(int)ct[b].size()||ct[b][s.t[b]]!=y))b++;
 if(b==B)return -1e90;State z=s;if(!bind(z,y,p))return -1e90;
 uint64_t ctx=0;int h=0;double score=0;
 for(int t=0;t<z.t[b];t++){ctx=(ctx*A+z.text[b][t])%powers[4];h=min(4,h+1);}
 while(z.t[b]<(int)ct[b].size()){
  int origin=z.q[ct[b][z.t[b]]];if(origin<0)break;
  int pos=0;while(pos<N&&z.d[b][pos]!=origin)pos++;
  if(pos>=3*A||pos%3)return -1e90;int a=pos/3;
  if(z.t[b]<(int)crib[b].size()&&crib[b][z.t[b]]!=a)return -1e90;
  int n=min(h+1,5);score+=language.empty()?-log((double)A):language[offsets[n]+ctx*A+a];
  ctx=(ctx*A+a)%powers[4];h=min(4,h+1);advance(z,b,a);
 }return score;
}
void dfs(State s,int used=0){''')
s=s.replace(' if(done){emit(s);return;}',' if(done){if(arm!=1||used==discrepancy_budget)emit(s);return;}')
s=s.replace(' // Intersect every simultaneous',' roots_after_propagation++;\n // Intersect every simultaneous')
s=s.replace(' for(int p:bestsites){State child=s;if(bind(child,besty,p)){branches++;dfs(child);}if(stopped||limited)return;}', ''' if(!keyword_named){naming_keywords++;keyword_named=true;}
 if(arm==1){vector<pair<int,double>> ranked;for(int p:bestsites)ranked.push_back({p,branch_score(s,besty,p)});
 stable_sort(ranked.begin(),ranked.end(),[](auto x,auto y){return x.second>y.second||(x.second==y.second&&x.first<y.first);});bestsites.clear();for(auto x:ranked)bestsites.push_back(x.first);}
 for(int i=0;i<(int)bestsites.size();i++){int cost=arm==1&&i>0;
  if(arm==1&&used+cost>discrepancy_budget){budget_cut=true;continue;}
  int p=bestsites[i];State child=s;if(bind(child,besty,p)){branches++;dfs(child,used+cost);}if(stopped||limited)return;
 }''')
s=s.replace('if(!bind(s,y,p)){prefixreject++;return;}advance(s,b,a);','if(fault!=4&&!bind(s,y,p)){prefixreject++;return;}advance(s,b,a);')
s=s.replace(' dfs(s);\n}', ''' roots_after_prefix++;keyword_named=false;
 if(arm==1){for(int d=0;d<=N;d++){discrepancy_budget=d;budget_cut=false;dfs(s);if(stopped||limited||!budget_cut)break;}}
 else dfs(s);
}''')
s=s.replace(' tracing=argc>1;',''' if(argc<3)return 7;arm=stoi(argv[1]);tracing=argc>3;
 if(string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);if(language.empty())return 8;}''')
s=s.replace(' if(N>NN||B>BB||3*A>N||A>27)return 2;',''' if(N>NN||B>BB||3*A>N||A>27)return 2;
 powers[0]=1;for(int i=1;i<=5;i++){powers[i]=powers[i-1]*A;offsets[i]=i==1?0:offsets[i-1]+powers[i-1];}
 if(!language.empty()&&language.size()!=offsets[5]+powers[5])return 9;''')
s=s.replace(' started=chrono::steady_clock::now();keyword(0);',''' if(fault==3)for(int a=0;a<A;a++)for(int v=0;v<base;v++)swap(pull[a][v][0],pull[a][v][1]);
 started=chrono::steady_clock::now();keyword(0);''')
s=s.replace('<<stream_hash<<"}\\n"','''<<stream_hash<<",\\\"language_evaluations\\\":"<<language_evaluations<<",\\\"naming_keywords\\\":"<<naming_keywords<<",\\\"roots_after_prefix\\\":"<<roots_after_prefix<<",\\\"propagated_branch_nodes\\\":"<<roots_after_propagation<<",\\\"physical_finishes\\\":"<<physical_finishes<<",\\\"discrepancy_budget\\\":"<<discrepancy_budget<<"}\\n"''')
(ROOT/'scripts/cg1027_engine.cpp').write_text(s)
for name,src in [('reference','cg1027_reference.cpp'),('engine','cg1027_engine.cpp')]:subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
write(R/'BUILD1027.json',dict(files=[pin(ROOT/'scripts/cg1027_engine.cpp'),pin(ROOT/'scripts/cg1027_reference.cpp'),pin(G/'engine'),pin(G/'reference')],semantics='981 MRV variable choice; 1013 forced-path order-five score on first frontier body; exact non-first-choice discrepancy bands, no score rejection; independent physical leaf finish',uniform='arm0 preserves numeric site order and all original dfs calls'))
