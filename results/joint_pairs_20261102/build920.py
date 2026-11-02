"""Task-owned mechanical extension of pinned P874; never edits its source."""
from pins920 import *
def main():
    s=(ROOT/'results/solver_r2_20261102/solver874.cpp').read_text()
    s=s.replace('// R1 lazy card paths. Exact DFS over partial involutions, no language model.', '// Step920 P874 extension: partial labels, hard joint classes, root cubes. No language search.')
    s=s.replace('int N,A,B;double cap;', 'int N,A,B,K=3,cube=-1;double cap;')
    s=s.replace('vector<int> bank,deck,bankindex,poolid,T,initialT;', 'vector<int> bank,deck,bankindex,poolid,T,initialT,solutionD;vector<pair<int,int>> labeltrail;vector<Mask> labeldom;')
    s=s.replace('pairs>3','pairs>K').replace('3-pairs','K-pairs').replace('pairs==3','pairs==K').replace('pairs<3','pairs<K').replace('paircount(a,s)>3','paircount(a,s)>K')
    s=s.replace('void setvalue(int a,int p,int q)', '''bool label(int c,int p){
  if(deck[p]>=0)return deck[p]==c;
  if(!(labeldom[c]&bit(p)))return false;
  for(int x:deck)if(x==c)return false;
  deck[p]=c;labeltrail.push_back({c,p});
  for(int b=0;b<B;b++)lastpos[b][c]=p;
  return true;
 }
 bool pick(Query &q,int v){return q.a==A?label(q.p,v):assign(q.a,q.p,v);}
 void unlabel(size_t m){while(labeltrail.size()>m){auto [c,p]=labeltrail.back();labeltrail.pop_back();deck[p]=-1;for(int b=0;b<B;b++)lastpos[b][c]=-1;}}
 void setvalue(int a,int p,int q)''')
    old='queries++;int c=cipher[b][t],p=lastpos[b][c],j=lasttime[b][c];'
    new=old+'''
    if(p<0){Query z;z.a=A;z.p=c;z.b=b;z.target=t;
     for(int v=0;v<N;v++)if(deck[v]<0&&(labeldom[c]&bit(v)))z.values.push_back(v);
     if(z.values.empty()){conflicts++;return -1;}
     if(choice.a<0||z.values.size()<choice.values.size())choice=z;
     continue;
    }'''
    assert old in s;s=s.replace(old,new)
    s=s.replace('Mask m=bit(init);size_t oi=0;', 'Mask m=init==N?labeldom[c]:bit(init);size_t oi=0;')
    # full label matching is implicit through injective label assignments; paths
    # relax unassigned labels to domains, so they cannot prune a valid key.
    s=s.replace('solutionT=T;\n  if(enumerate)', '''solutionT=T;solutionD=deck;vector<int>unused;
  for(int c=0;c<N;c++)if(find(deck.begin(),deck.end(),c)==deck.end())unused.push_back(c);
  int ix=0;for(int &c:solutionD)if(c<0)c=unused[ix++];
  if(enumerate)''')
    # Enumeration is used only on catalogues where every face occurs. Avoid
    # silently treating arbitrary unobserved completions as an exhaustive set.
    s=s.replace('if(enumerate){if(firstwitness', 'if(enumerate&& !unused.empty())throw runtime_error("enumeration requires every face observed");\n  if(enumerate){if(firstwitness')
    s=s.replace('solutionT=T;solutionD=deck;vector<int>unused;', 'solutionT=T;if(solutionD.empty())solutionD=deck;vector<int>unused;')
    s=s.replace('(nodes&15)==1','(nodes&3)==1')
    s=s.replace('while(true){int state=baseprop(choice);', 'while(true){if(elapsed()>=cap){timedout=true;return -1;}int state=baseprop(choice);')
    s=s.replace('pathpasses++;if(!infer())return false;', 'pathpasses++;if(elapsed()>=cap){timedout=true;return false;}if(!infer())return false;')
    # Root cube covers half the deterministic first-decision values.
    marker='  branches+=q.values.size();'
    s=s.replace(marker,'''  if(depth==0&&cube>=0){size_t mid=(q.values.size()+1)/2;
   if(cube==0)q.values.resize(mid);else q.values.erase(q.values.begin(),q.values.begin()+mid);
  }
'''+marker)
    s=s.replace('size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size();','size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size(),lm=labeltrail.size();')
    s=s.replace('if(assign(q.a,q.p,v)&&dfs(depth+1))','if(pick(q,v)&&dfs(depth+1))')
    s=s.replace('undo(mark,eventmark);while(domtrail.size()>dm)', 'undo(mark,eventmark);unlabel(lm);while(domtrail.size()>dm)')
    s=s.replace('f>>N>>A>>B>>cap>>seed;', 'f>>N>>A>>B>>cap>>seed>>K>>cube;')
    s=s.replace('lastpos.assign(B,vector<int>(N,0));','lastpos.assign(B,vector<int>(N,-1));')
    s=s.replace('for(int p=0;p<N;p++)lastpos[b][deck[p]]=p;', 'for(int p=0;p<N;p++)if(deck[p]>=0)lastpos[b][deck[p]]=p;')
    marker='  int h,e,l,en,se;'
    s=s.replace(marker,'''  labeldom.assign(N,allmask);
  for(auto &ct:cipher)for(int t=0;t<min(4,(int)ct.size());t++){
   Mask allowed=0;for(int r:bank)allowed|=bit((r+t)%N);labeldom[ct[t]]&=allowed;
  }
'''+marker)
    # Report actual executed partition for a separate input-path audit.
    s=s.replace('set<vector<vector<int>>> uniqueplain', '''uint64_t eqhash=1469598103934665603ULL;
  for(int c:classes){eqhash^=uint64_t(c+1);eqhash*=1099511628211ULL;}
  set<vector<vector<int>>> uniqueplain''')
    before,emit=s.split(' void emit(',1)
    s=before+' void emit('+emit.replace('<<",\\\"nodes\\\":"<<nodes', '<<",\\\"eqhash\\\":\\\""<<eqhash<<"\\\",\\\"nodes\\\":"<<nodes')
    s=s.replace('o<<"],\\\"T\\\":[";', 'o<<"],\\\"D\\\":[";for(size_t j=0;j<solutionD.size();j++){if(j)o<<",";o<<solutionD[j];}o<<"],\\\"T\\\":[";')
    # rank is disabled in production; labels never reach the action heuristic.
    s=s.replace('if(haslm||(!hard&&!eq.empty()))','if(false)')
    path=D/'joint920.cpp';path.write_text(s)
    subprocess.run(['clang++','-O2','-std=c++17',str(path),'-o',str(G/'joint920')],check=True)
    clock('P_extension_built')
if __name__=='__main__':main()
