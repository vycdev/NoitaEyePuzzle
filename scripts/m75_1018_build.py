"""Build only task-owned copies; historical puzzle consumers stay untouched."""
from m75_1018_common import *
EXTRA=r'''
int proposal=0,component[BB][LL];
vector<vector<pair<int,int>>> members;
uint64_t tie_rejects=0,prior_rejects=0,ac_checks=0,ac_removed=0,first_hit_nodes=0;
uint64_t named_hist[84]{},word_nodes[901]{};int max_named=0,last_word0=-1,last_word1=-1;
bool naming_ok(const State&s){
 if(proposal==3){for(int y=0;y<min(8,N);y++)if(s.q[y]>=0&&s.q[y]!=y)return false;}
 if(proposal==4){
  int K=min(12,N),prev=-1,prevlabel=-1;
  for(int y=0;y<K;y++)if(s.q[y]>=0){
   int p=s.q[y];if(p<=prev)return false;
   int free=0;for(int v=prev+1;v<p;v++)if(s.iq[v]<0)free++;
   if(free<y-prevlabel-1)return false;prev=p;prevlabel=y;
  }
  int free=0;for(int v=prev+1;v<N;v++)if(s.iq[v]<0)free++;
  if(free<K-prevlabel-1)return false;
 }
 if(proposal==5){
  int K=min(6,N),pivot=-1;for(int y=0;y<K;y++)if(s.q[y]>=0){pivot=y;break;}
  if(pivot<0)return true;
  bool any=false;
  for(int a=1;a<N;a++)if(gcd(a,N)==1){
   int b=(s.q[pivot]-a*pivot)%N;if(b<0)b+=N;bool ok=true;
   for(int y=0;y<K;y++){int p=(a*y+b)%N;
    if((s.q[y]>=0&&s.q[y]!=p)||(s.iq[p]>=0&&s.iq[p]!=y)){ok=false;break;}
   }
   if(ok){any=true;break;}
  }
  if(!any)return false;
 }
 return true;
}
bool literal_ok(const State&s,int b,int t,int a){
 if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)return false;
 if(proposal==1||proposal==6){
  for(auto [c,u]:members[component[b][t]]){
   if(u<s.t[c]&&s.text[c][u]!=a){tie_rejects++;return false;}
   if(u<(int)crib[c].size()&&crib[c][u]>=0&&crib[c][u]!=a){tie_rejects++;return false;}
  }
 }
 return true;
}
bool arc_domains(const State&s,uint32_t*domains){
 for(int b=0;b<B;b++){
  domains[b]=0;if(s.t[b]>=(int)ct[b].size())continue;
  for(int a=0;a<A;a++)if(literal_ok(s,b,s.t[b],a)&&s.iq[s.d[b][readsite[a]]]<0)domains[b]|=1u<<a;
  if(!domains[b])return false;
 }
 if(proposal!=2)return true;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)if(domains[b])for(int c=0;c<B;c++)if(c!=b&&domains[c]){
   uint32_t old=domains[b];int t=s.t[b],u=s.t[c];
   int y=ct[b][t],z=ct[c][u],f=b<c?fork_at[b][c]:fork_at[c][b];
   for(int a=0;a<A;a++)if(domains[b]&(1u<<a)){
    bool supported=false;int p=s.d[b][readsite[a]];
    for(int d=0;d<A;d++)if(domains[c]&(1u<<d)){
     ac_checks++;int q=s.d[c][readsite[d]];
     bool ok=((y==z)==(p==q));
     if(t==u&&t<f)ok=ok&&a==d;
     if(t==u&&t==f)ok=ok&&a!=d;
     if(ok){supported=true;break;}
    }
    if(!supported){domains[b]&=~(1u<<a);ac_removed++;}
   }
   if(!domains[b])return false;
   if(domains[b]!=old)change=true;
  }
 }
 return true;
}
'''
def main():
    clock('stage2_build_before');check(30,7200)
    f=read(R/'PROPOSAL_FREEZE1018.json');assert sha(R/'PROPOSALS1018.json')==f['proposals_sha256']
    s=(ROOT/'scripts/rf1017_relation.cpp').read_text()
    s=s.replace('bool bind(State &s,int y,int p){',EXTRA+'\nbool bind(State &s,int y,int p){')
    s=s.replace('s.q[y]=p;s.iq[p]=y;return true;','s.q[y]=p;s.iq[p]=y;if(!naming_ok(s)){prior_rejects++;return false;}return true;')
    s=s.replace('  hits++;legalwords.insert','  for(int y=0;y<N;y++)s.iq[s.q[y]]=y;\n  if(!naming_ok(s))continue;\n  if(!first_hit_nodes)first_hit_nodes=nodes;\n  hits++;legalwords.insert')
    # If a full-size text leaves some names unseen, find a legal completion;
    # only then may mode0 stop. Finite mode1 still enumerates every completion.
    s=s.replace(' }while(mode==1&&next_permutation(sites.begin(),sites.end()));','  if(mode!=1)return;\n }while(next_permutation(sites.begin(),sites.end()));')
    s=s.replace('nodes++;if((nodes&1023)==0&&timeout())return;','nodes++;int named=0;for(int y=0;y<N;y++)named+=s.q[y]>=0;named_hist[named]++;max_named=max(max_named,named);word_nodes[w[0]*A+w[1]]++;if((nodes&1023)==0&&timeout())return;')
    s=s.replace('if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]>=0&&crib[b][s.t[b]]!=a)return;','if(!literal_ok(s,b,s.t[b],a))return;')
    s=s.replace(' bool seen[NN]={};',' uint32_t candidate[BB];if(!arc_domains(s,candidate))return;\n bool seen[NN]={};')
    s=s.replace('for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]<0||crib[c][s.t[c]]==a){','for(int a=0;a<A;a++)if(candidate[c]&(1u<<a)){')
    s=s.replace('if(timeout())return;words++;','if(timeout())return;words++;last_word0=w[0];last_word1=w[1];')
    s=s.replace('for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);','if(proposal==3)for(int y=0;y<min(8,N);y++)if(!bind(s,y,y))return;\n for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);')
    marker=' for(int b=0;b<B;b++)for(int c=b+1;c<B;c++){\n  int n=min(ct[b].size(),ct[c].size()),t=0;'
    inject=''' int count=0;cin>>proposal>>count;vector<int>parent(B*LL);iota(parent.begin(),parent.end(),0);
 auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
 while(count--){int b,t,c,u;cin>>b>>t>>c>>u;if(b<0||b>=B||c<0||c>=B||t<0||u<0||t>=(int)ct[b].size()||u>=(int)ct[c].size())return 6;parent[root(c*LL+u)]=root(b*LL+t);}
 members.resize(B*LL);for(int b=0;b<B;b++)for(int t=0;t<(int)ct[b].size();t++){int r=root(b*LL+t);component[b][t]=r;members[r].emplace_back(b,t);}
'''
    assert marker in s;s=s.replace(marker,inject+marker)
    marker='<<",\\\"relation_rejects\\\":"<<relation_rejects<<"}\\n";'
    # Keep the complete old summary and append task-specific counters.
    old='<<relation_rejects<<"}\\n";'
    new=r'''<<relation_rejects<<",\"tie_rejects\":"<<tie_rejects<<",\"prior_rejects\":"<<prior_rejects<<",\"ac_checks\":"<<ac_checks<<",\"ac_removed\":"<<ac_removed<<",\"first_hit_nodes\":"<<first_hit_nodes<<",\"max_named\":"<<max_named<<",\"last_keyword\":["<<last_word0<<","<<last_word1<<"],\"named_hist\":[";
 for(int i=0;i<=N;i++)cout<<(i?",":"")<<named_hist[i];cout<<"],\"word_nodes\":[";
 for(int i=0;i<A*A;i++)cout<<(i?",":"")<<word_nodes[i];cout<<"]}\n";'''
    assert old in s;s=s.replace(old,new)
    path=ROOT/'scripts/m75_1018_engine.cpp';path.write_text(s)
    subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(G/'engine')],check=True)
    # Owned pure adapters: importing them never opens another task's outputs.
    for old,new in [('rf1017_models.py','models.py'),('rf1017_nulls.py','nulls.py')]:
        text=(ROOT/'scripts'/old).read_text().replace('from rf1017_common import','from m75_1018_common import').replace('null1017.dylib','null1018.dylib')
        (ROOT/'scripts'/('m75_1018_'+new)).write_text(text)
    write(R/'BUILD1018.json',dict(parent_sha256=sha(ROOT/'scripts/rf1017_relation.cpp'),source_sha256=sha(path),binary_sha256=sha(G/'engine'),command='clang++ -O3 -std=c++17 scripts/m75_1018_engine.cpp -o results/marathon75_1018_20261104/generated/engine',new_counters=['tie_rejects','prior_rejects','ac_removed','first_hit_nodes','named_hist','word_nodes'],baseline_sha256=sha(G/'baseline_relation')))
    clock('stage2_build_done')
if __name__=='__main__':main()
