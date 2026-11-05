"""P1 legality consumer with optional hard propagation or soft pair penalties."""
from tp1057_common import *
def main():
 s=(ROOT/'scripts/hy1019_engine.cpp').read_text()
 s=s.replace('array<Body,BB> body;', 'array<Body,BB> body; array<int,1027> eq,pt;')
 s=s.replace('vector<int> domains[4], ciphertext[BB], crib[BB];', '''vector<int> domains[4], ciphertext[BB], crib[BB];
int tie_mode=0, total=0, off[BB]{}, component[1027]; vector<pair<int,int>> tie_pairs; vector<array<int,4>> root_order;
int find_component(int p){return component[p]==p?p:component[p]=find_component(component[p]);}
void join_component(int a,int b){a=find_component(a);b=find_component(b);if(a!=b)component[b]=a;}
bool record_letter(State&s,int b,int a){int p=off[b]+s.body[b].pos,c=find_component(p);if(s.eq[c]>=0&&s.eq[c]!=a)return false;s.eq[c]=a;s.pt[p]=a;return true;}
''')
 s=s.replace('int t=bs.pos,lab=ciphertext[b][t],a=-1;\n    if(t<(int)crib[b].size()){\n     a=crib[b][t];', '''int t=bs.pos,lab=ciphertext[b][t],a=-1;
    int want=s.eq[find_component(off[b]+t)];
    if(t<(int)crib[b].size()){if(want>=0&&want!=crib[b][t])return false;want=crib[b][t];}
    if(want>=0){
     a=want;''')
 s=s.replace('advance(bs,a);changed=true;', 'if(!record_letter(s,b,a))return false;advance(bs,a);changed=true;')
 s=s.replace('assign_card(child,lab,c.site);advance(child.body[chosen],c.a);search(child,used+cost);', 'assign_card(child,lab,c.site);if(!record_letter(child,chosen,c.a))continue;advance(child.body[chosen],c.a);search(child,used+cost);')
 s=s.replace('Evaluation v;evaluations++;','Evaluation v;evaluations++;auto eq=root.eq;auto pt=root.pt;')
 s=s.replace('   advance(z,a);\n  }\n  v.depth', '''   int pos=off[b]+z.pos,c=find_component(pos);
   if(eq[c]>=0&&eq[c]!=a){v.full=false;break;}eq[c]=a;pt[pos]=a;
   advance(z,a);
  }
  v.depth''')
 s=s.replace('}v.fitness=6*v.depth+v.lp;return v;', '''}v.fitness=6*v.depth+v.lp;
 if(tie_mode==2)for(auto [a,b]:tie_pairs)if(pt[a]>=0&&pt[b]>=0&&pt[a]!=pt[b])v.fitness-=6;
 return v;''')
 # More best-state evidence without changing proposal acceptance or root visits.
 s=s.replace('if(arm==2)anneal(initial);else search(initial);','if(arm==2)anneal(initial);else search(initial);')
 s=s.replace('State initial;initial.q.fill(-1);initial.owner.fill(-1);','State initial;initial.q.fill(-1);initial.owner.fill(-1);initial.eq.fill(-1);initial.pt.fill(-1);total=0;')
 s=s.replace('int n,p;cin>>n>>p;ciphertext[b].resize(n);', 'int n,p;cin>>n>>p;off[b]=total;total+=n;ciphertext[b].resize(n);')
 s=s.replace('if(!cin)return 4;began=Clock::now();', '''int pair_count,open_count,root_count;cin>>tie_mode>>pair_count;
  tie_pairs.clear();for(int i=0;i<pair_count;i++){int a,b;cin>>a>>b;tie_pairs.push_back({a,b});}
  iota(component,component+total,0);cin>>open_count;for(int i=0;i<open_count;i++){int a,b;cin>>a>>b;join_component(a,b);}
  if(tie_mode==1)for(auto [a,b]:tie_pairs)join_component(a,b);
  cin>>root_count;root_order.clear();for(int i=0;i<root_count;i++){int id;cin>>id;root_order.push_back({id/A,id%A,0,0});}
  if(!cin)return 4;began=Clock::now();''')
 start=s.index('  for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3]){',s.index('int main'))
 s=s[:start]+s[start:].replace('  for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3]){', '''  if(root_order.empty())for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3])root_order.push_back({w0,w1,w2,w3});
  for(auto word:root_order){int w0=word[0],w1=word[1],w2=word[2],w3=word[3];''',1)
 s=s.replace('   if(arm==1||arm==5){for(int d=0;', '''   State audit=initial;bool legal=propagate(audit);int bound=0,depth=0;for(int l=0;l<N;l++)bound+=audit.q[l]>=0;for(int b=0;b<B;b++)depth+=audit.body[b].pos;
   cout<<"{\\\"type\\\":\\\"root\\\",\\\"keyword\\\":["<<w0<<","<<w1<<",0,0],\\\"legal\\\":"<<(legal?"true":"false")<<",\\\"bound\\\":"<<bound<<",\\\"depth\\\":"<<depth<<",\\\"q\\\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<audit.q[l];cout<<"]}"<<endl;
   if(arm==1||arm==5){for(int d=0;''')
 # Remember keyword alongside every annealing and partial-DFS selected state.
 s=s.replace('array<int,NN> best_q,preferred_q;', 'array<int,NN> best_q,preferred_q;array<int,4> best_word;')
 s=s.replace('best_q=s.q;', 'best_q=s.q;copy(keyword,keyword+4,best_word.begin());')
 # keyword must be declared before keepbest.
 s=s.replace('array<int,4> best_word;', 'array<int,4> best_word;int keyword[4];').replace('action[30][NN], keyword[4];','action[30][NN];')
 s=s.replace(' best_q=bestq;best_depth=', ' copy(keyword,keyword+4,best_word.begin());best_q=bestq;best_depth=')
 s=s.replace('<<",\\\"best_prefix_depth\\\":"<<best_depth', '<<",\\\"best_keyword\\\":["<<best_word[0]<<","<<best_word[1]<<",0,0]"<<",\\\"best_prefix_depth\\\":"<<best_depth')
 p=ROOT/'scripts/tp1057_engine.cpp';p.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'engine')],check=True)
 for rel,out in [('results/language_naming_1013_20261104/generated/A27_N83.actions','A27.actions'),('results/language_naming_1013_20261104/generated/models/A27_order5.bin','A27_order5.bin'),('results/root_prior_1048_20261105/generated/tables/A4_A27.logs','A4_A27.logs')]:shutil.copyfile(locate(rel),G/'tables'/out)
 write(R/'BUILD1057.json',dict(binary=pin(G/'engine'),source=pin(p),base=pin(ROOT/'scripts/hy1019_engine.cpp'),workers=1,hard='All-hit m6ties plus supplied opening equality components propagate exact letter/name bindings.',soft='Only opening equality components are compulsory; score subtracts6for every detected pair with unequal decoded letters. Every pair is used.',baseline='mode0, identical P1 proposals and1:4anneal/LDS shares. All729roots visited by1048order without truncation. Root order changes visit order only.'))
 clock('stage2_build_checkpoint')
if __name__=='__main__':main()
