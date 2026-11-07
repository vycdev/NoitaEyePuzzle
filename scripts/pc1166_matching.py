"""Task-owned exact matching-domain filter construction."""
from pc1166_common import *
p=ROOT/'scripts/pc1166_solver.cpp';s=p.read_text();start=s.index('bool matching(');end=s.index('// Exact modular graph',start)
s=s[:start]+'''// Regin-style alternating reachability. Keep an edge iff it is matched,
// belongs to an alternating cycle, or can reach an unmatched site.
bool matching(State&s,bool&changed){
 vector<int> owner(n,-1),mate(A,-1);
 function<bool(int,vector<int>&)>visit=[&](int a,vector<int>&seen){
   U m=s.B[a];while(m){int x=first(m);m&=m-1;if(seen[x])continue;seen[x]=1;
     if(owner[x]<0||visit(owner[x],seen)){owner[x]=a;mate[a]=x;return true;}}
   return false;};
 for(int a=0;a<A;a++){vector<int>v(n);if(!visit(a,v))return false;}
 int V=A+n;vector<U>reach(V);U free=0;
 for(int i=0;i<V;i++)reach[i]=bit(i);
 for(int a=0;a<A;a++){U m=s.B[a];while(m){int x=first(m);m&=m-1;
   if(mate[a]==x)reach[A+x]|=bit(a);else reach[a]|=bit(A+x);}}
 for(int x=0;x<n;x++)if(owner[x]<0)free|=bit(A+x);
 for(int k=0;k<V;k++)for(int i=0;i<V;i++)if(reach[i]&bit(k))reach[i]|=reach[k];
 for(int a=0;a<A;a++){U allowed=0,m=s.B[a];while(m){int x=first(m);m&=m-1;
   if(mate[a]==x||(reach[A+x]&bit(a))||(reach[A+x]&free))allowed|=bit(x);}
   if(!allowed)return false;changed|=allowed!=s.B[a];s.B[a]=allowed;}
 return true;
}
''' +s[end:];s=s.replace('matching(s.B)','matching(s,changed)');p.write_text(s)
