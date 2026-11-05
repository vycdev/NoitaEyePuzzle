"""Create a separate stronger exact engine; preserve the frozen baseline."""
from pd1086_common import *
def main():
 source=(ROOT/'scripts/pd1086_search.cpp').read_text()
 old=' State initial;initial.d.assign(N,(Bits(1)<<N)-1);'
 extra='''
 // Universal per-site reachability over ALL action histories. This is a
 // relaxation: no future source or repeated-glyph consistency is assumed.
 // R_l(x) = union_c R_(l-1)(U_c(x)); P(prefix)(R_l(bank)) contains every
 // possible later emitted position. Intersection commutes with P, so all
 // occurrences of one glyph in a ready subtree can be folded in advance.
 int maxLength=0;for(auto&r:ct)maxLength=max(maxLength,(int)r.size());
 vector<vector<Bits>> reach(maxLength+1,vector<Bits>(N));
 for(int x=0;x<N;x++)reach[0][x]=Bits(1)<<x;
 for(int t=1;t<=maxLength;t++)for(int x=0;x<N;x++)for(int cl=0;cl<K;cl++)reach[t][x]|=reach[t-1][U[cl][x]];
 vector<Bits>ports(maxLength+1);for(int t=0;t<=maxLength;t++)for(int a=0;a<A;a++)ports[t]|=reach[t][bank[a]];
 vector<vector<pair<int,Bits>>> future(trie.size());
 for(int root=1;root<(int)trie.size();root++){
  vector<Bits>allowed(N,(Bits(1)<<N)-1);vector<bool>seenGlyph(N);
  function<void(int)>visit=[&](int node){int g=trie[node].glyph,delta=trie[node].depth-trie[root].depth;allowed[g]&=ports[delta];seenGlyph[g]=true;for(auto [y,ch]:trie[node].children)visit(ch);};visit(root);
  for(int g=0;g<N;g++)if(seenGlyph[g])future[root].push_back({g,allowed[g]});
 }
 auto simplePropagate=propagate;
 propagate=[&](State&s){bool change=true;while(change){change=false;for(auto&r:s.ready)for(auto[g,mask]:future[r.node]){Bits transformed=0;for(Bits z=mask;z;z&=z-1)transformed|=Bits(1)<<r.P[low(z)];Bits nd=s.d[g]&transformed;if(!nd)return false;if(nd!=s.d[g]){s.d[g]=nd;change=true;}}
  int previous=s.done;if(!simplePropagate(s))return false;if(s.done!=previous)change=true;
 }return true;};
 State initial;initial.d.assign(N,(Bits(1)<<N)-1);'''
 assert old in source;source=source.replace(old,extra);target=ROOT/'scripts/pd1086_search_reach.cpp';target.write_text(source)
 if '--compile'in sys.argv:subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'search_reach')],check=True)
if __name__=='__main__':main()
