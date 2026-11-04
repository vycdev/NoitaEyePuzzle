"""Reproducible instrumentation of pinned992; never mutates an earlier script."""
from n1x995_common import *
def restore_baseline(base):
 base=base.replace('#include <vector>\n#include <fstream>','#include <vector>').replace('vector<uint8_t> supplied;\n','')
 base=base.replace('int main(int argc,char**argv){\n if(argc!=2)return 8;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}','int main(){')
 return base.replace('  if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*27+w1)*A+a)*N+p];\n','')
def build():
 s=(ROOT/'scripts/clrt992_engine.cpp').read_text()
 s=s.replace('#include <vector>','#include <vector>\n#include <fstream>\n#include <random>\n#include <set>\n#include <bitset>')
 s=s.replace('struct Body {','using Deps=bitset<84>;\nstruct Body { Deps why;')
 s=s.replace('array<int,NN> q, owner;','array<int,NN> q, owner; array<Deps,NN> why;')
 s=s.replace('int N,A,B,limit,enumerate_unused; double cap;','''int N,A,B,limit,enumerate_unused,variant,profile; double cap;
uint64_t seed, localnodes=0, nodebudget=0, restarts=0, learned=0, backjumps=0, checks=0;
bool restart_cut=false; mt19937_64 rng; vector<uint8_t> supplied;
vector<int> bodyorder, letterorder;
uint64_t bydepth[84]{},bybody[9]{},bylabel[83]{},choices[28]{},fails[4]{};
int decision_label[84],decision_site[84];
struct Clause{vector<pair<int,int>> literals;}; vector<Clause> clauses;
set<vector<int>> emitted;
Deps conflict;''')
 s=s.replace('void emit(State& s){','void emit(State& s){')
 s=s.replace('  cout<<"{\\"type\\":\\"witness\\",\\"keyword\\":[";', '''  vector<int> signature(keyword,keyword+4);for(int l=0;l<N;l++)signature.push_back(complete.q[l]);
  if(!emitted.insert(signature).second)continue;
  cout<<"{\\"type\\":\\"witness\\",\\"keyword\\":[";''')
 a=s.index('void search(State s){');b=s.index('int main(){',a)
 search=r'''
void learn(const State&s,Deps d){
 if(variant!=2||d.none()||d.count()>10)return;
 Clause c;for(int i=0;i<84;i++)if(d[i])c.literals.emplace_back(decision_label[i],decision_site[i]);
 if(clauses.size()==512)clauses.erase(clauses.begin());clauses.push_back(move(c));learned++;
}
bool bind(State&s,int lab,int site,Deps why){
 if(s.q[lab]>=0){if(s.q[lab]==site)return true;conflict=why|s.why[lab];fails[0]++;return false;}
 if(s.owner[site]>=0){conflict=why|s.why[s.owner[site]];fails[1]++;return false;}
 s.q[lab]=site;s.owner[site]=lab;s.why[lab]=why;return true;
}
Deps search(State s,int depth=0){
 uint64_t entry_witnesses=witnesses;
 nodes++;localnodes++;if(profile)bydepth[depth]++;
 if((nodes&1023)==0&&expired()){capped=true;return {};}
 if(nodebudget&&localnodes>=nodebudget){restart_cut=true;return {};}
 if(variant==2)for(auto&c:clauses){
  bool hit=true;Deps d;
  for(auto [l,p]:c.literals){checks++;if(s.q[l]!=p){hit=false;break;}d|=s.why[l];}
  if(hit){fails[3]++;return d;}
 }
 bool changed=true;
 while(changed){changed=false;
  for(int b:bodyorder){Body&bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,lab=ciphertext[b][t],a=-1;
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!bind(s,lab,bs.deck[3*a],bs.why)){learn(s,conflict);return conflict;}
    }else if(s.q[lab]>=0){
     int site=s.q[lab];for(int j=0;j<A;j++)if(bs.deck[3*j]==site){a=j;break;}
     if(a<0){conflict=bs.why|s.why[lab];fails[2]++;learn(s,conflict);return conflict;}
    }else break;
    bs.why|=s.why[lab];advance(bs,a);changed=true;
   }
  }
 }
 int chosen=-1;
 for(int b:bodyorder)if(s.body[b].pos<(int)ciphertext[b].size())
  if(chosen<0||s.body[b].pos>s.body[chosen].pos)chosen=b;
 if(chosen<0){emit(s);return {};}
 int lab=ciphertext[chosen][s.body[chosen].pos];
 if(profile){bybody[chosen]++;bylabel[lab]++;}
 Deps reason=s.body[chosen].why;int count=0;
 for(int a:letterorder){
  int site=s.body[chosen].deck[3*a];
  if(s.owner[site]>=0){reason|=s.why[s.owner[site]];continue;}
  count++;State child=s;Deps d=s.body[chosen].why;d.set(depth);
  decision_label[depth]=lab;decision_site[depth]=site;
  if(!bind(child,lab,site,d))abort();
  child.body[chosen].why|=d;advance(child.body[chosen],a);
  uint64_t before=witnesses;Deps result=search(child,depth+1);
  if(capped||limited||restart_cut)return {};
  // A witness is a satisfying subtree, so conflict-directed skipping is
  // disabled for that return. Exhaustive enumeration still visits siblings.
  if(variant==2&&witnesses==before&&!result[depth]){backjumps++;learn(s,result);return result;}
  result.reset(depth);reason|=result;
 }
 if(profile)choices[count]++;
 if(variant==2&&witnesses==entry_witnesses)learn(s,reason);
 return reason;
}
int luby(int x){int k=1;while((1<<k)-1<x)k++;if(x==(1<<k)-1)return 1<<(k-1);return luby(x-(1<<(k-1))+1);}
void ordering(bool randomized){
 bodyorder.clear();letterorder.clear();for(int b=B-1;b>=0;b--)bodyorder.push_back(b);for(int a=0;a<A;a++)letterorder.push_back(a);
 if(randomized){shuffle(bodyorder.begin(),bodyorder.end(),rng);shuffle(letterorder.begin(),letterorder.end(),rng);}
}
'''
 s=s[:a]+search+s[b:]
 s=s.replace('int main(){','int main(int argc,char**argv){\n if(argc!=2)return 8;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}')
 s=s.replace('cin>>N>>A>>B>>cap>>limit>>enumerate_unused;','cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>variant>>seed>>profile; rng.seed(seed);')
 s=s.replace('  search(initial);','''  if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*27+w1)*A+a)*N+p];
  clauses.clear();
  if(variant==1){
   for(int r=1;;r++){ordering(true);localnodes=0;restart_cut=false;nodebudget=1048576ULL*luby(r);restarts++;search(initial);if(capped||limited||!restart_cut)break;}
  }else{ordering(seed!=0);nodebudget=0;search(initial);}
''')
 marker='     <<chrono::duration<double>(Clock::now()-began).count()<<"}"<<endl;'
 replacement=r'''     <<chrono::duration<double>(Clock::now()-began).count()
     <<",\"restarts\":"<<restarts<<",\"learned\":"<<learned<<",\"backjumps\":"<<backjumps<<",\"clause_literal_checks\":"<<checks;
 auto arr=[&](const char*name,uint64_t*p,int n){cout<<",\""<<name<<"\":[";for(int i=0;i<n;i++)cout<<(i?",":"")<<p[i];cout<<"]";};
 arr("by_depth",bydepth,84);arr("by_body",bybody,9);arr("by_label",bylabel,83);arr("branch_choices",choices,28);arr("conflicts",fails,4);
 cout<<"}"<<endl;'''
 assert marker in s;s=s.replace(marker,replacement)
 s=re.sub(r'\bvariant\b','search_mode',s);s=re.sub(r'\bbind\b','bind995',s)
 target=ROOT/'scripts/n1x995_engine.cpp';target.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'engine')],check=True,capture_output=True)
 # The fallback keeps992search literally unchanged; only the already tested
 # action-table input is added so the same search can consume the A4 prior.
 base=(ROOT/'scripts/clrt992_engine.cpp').read_text().replace('#include <vector>','#include <vector>\n#include <fstream>')
 base=base.replace('int N,A,B,limit,enumerate_unused;','vector<uint8_t> supplied;\nint N,A,B,limit,enumerate_unused;')
 base=base.replace('int main(){','int main(int argc,char**argv){\n if(argc!=2)return 8;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}')
 base=base.replace('  search(initial);','  if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*27+w1)*A+a)*N+p];\n  search(initial);')
 bp=ROOT/'scripts/n1x995_baseline.cpp';bp.write_text(base);subprocess.run(['clang++','-O3','-std=c++17',str(bp),'-o',str(G/'baseline')],check=True,capture_output=True)
 from n1x995_models import write_table
 table=write_table('M61_A4',G/'A4.actions')
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null995.dylib')],check=True,capture_output=True)
 assert restore_baseline(base)==(ROOT/'scripts/clrt992_engine.cpp').read_text()
 write(R/'BUILD995.json',dict(parent=sha(ROOT/'scripts/clrt992_engine.cpp'),source=sha(target),binary=sha(G/'engine'),a4=table,baseline_source_sha256=sha(bp),baseline_binary_sha256=sha(G/'baseline'),baseline_search_identical_after_removing_table_adapter=True))
if __name__=='__main__':build()
