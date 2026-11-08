"""Port all-cell path support and naming-first branching to the M1 puzzle."""
from pm1196_common import *
def build_source():
 s=(ROOT/'scripts/pm1196_baseline.cpp').read_text()
 s=s.replace('int A=27;bool enumerate=false;', 'int A=27;bool overprune=false;long phaseCalls=0,phaseRounds=0,namingBranches=0;double phaseSeconds=0;array<int,83> occurrences{};bool enumerate=false;')
 lo=s.index(' // Necessary local transition supports,');hi=s.index(' string signature(',lo)
 s=s[:lo]+r'''
 // M1's clock has no accumulated phase: tau[previous letter] selects v.
 // Each body is one chain. The chart overwrite at49 changes only the base
 // table; it MUST retain the predecessor letter across that boundary.
 bool propagate(int idx,int prev,Dom& d,array<int,27>& td,vector<unsigned>& ad){
  auto tick=chrono::steady_clock::now();phaseCalls++;
  const unsigned AA=(1u<<A)-1;int n=cells.size();ad.assign(n,AA);
  for(int z=0;z<n;z++){
   auto [b,t]=cells[z];int cr=known(b,t);
   if(cr>=0)ad[z]=1u<<cr;
   if(z<idx)ad[z]&=1u<<letters[z];
  }
  // Diagnostic mutant deliberately drops a known possible first letter.
  if(overprune&&n)ad[0]&=~1u;
  bool changed=true;
  vector<array<unsigned,6>> ca(n);vector<unsigned> fw(n),bw(n);
  while(changed){
   check();phaseRounds++;changed=false;auto old=d;
   if(!singleton(d))return false;
   if(old!=d)changed=true;
   int first=0;
   while(first<n){
    int last=first+1;while(last<n&&cells[last].second)last++;
    for(int z=first;z<last;z++){
     auto [b,t]=cells[z];int g=ct[b][t];ca[z].fill(0);
     int avail=t?0:1;
     if(t)for(unsigned pp=fw[z-1];pp;pp&=pp-1)avail|=td[__builtin_ctz(pp)];
     fw[z]=0;
     for(int v=0;v<r;v++)if(avail>>v&1){
      const auto&T=at(b,t,v);
      for(unsigned aa=ad[z];aa;aa&=aa-1){int a=__builtin_ctz(aa);if((d[g]>>T[a])&1)ca[z][v]|=1u<<a;}
      fw[z]|=ca[z][v];
     }
     if(!fw[z])return false;
    }
    bw[last-1]=fw[last-1];
    for(int z=last-1;z>first;z--){
     int useful=0;for(int v=0;v<r;v++)if(ca[z][v]&bw[z])useful|=1<<v;
     unsigned pp=0;for(unsigned a=fw[z-1];a;a&=a-1){int x=__builtin_ctz(a);if(td[x]&useful)pp|=1u<<x;}
     bw[z-1]=pp;if(!pp)return false;
    }
    for(int z=first;z<last;z++){
     auto [b,t]=cells[z];int g=ct[b][t];Bits sites=0;unsigned na=ad[z]&bw[z];if(!na)return false;
     if(na!=ad[z]){ad[z]=na;changed=true;}
     unsigned pd=t?bw[z-1]:0;int avail=t?0:1;
     if(t)for(unsigned pp=pd;pp;pp&=pp-1)avail|=td[__builtin_ctz(pp)];
     int useful=0;
     for(int v=0;v<r;v++)if(avail>>v&1){
      unsigned aa=ca[z][v]&bw[z];if(aa)useful|=1<<v;
      const auto&T=at(b,t,v);for(;aa;aa&=aa-1)sites|=Bits(1)<<T[__builtin_ctz(aa)];
     }
     Bits nd=d[g]&sites;if(!nd)return false;if(nd!=d[g]){d[g]=nd;changed=true;}
     if(t&&__builtin_popcount(pd)==1){int a=__builtin_ctz(pd),nv=td[a]&useful;if(!nv)return false;if(nv!=td[a]){td[a]=nv;changed=true;}}
    }
    first=last;
   }
  }
  array<int,83> q;bool ok=match(d,q);
  phaseSeconds+=chrono::duration<double>(chrono::steady_clock::now()-tick).count();return ok;
 }
''' +s[hi:]
 s=s.replace('memcpy(s.data()+35,d.data(),83*16);return s;', 'memcpy(s.data()+35,d.data(),83*16);for(int z=0;z<idx;z++)s.push_back(char(letters[z]));return s;')
 marker='  auto [b,t]=cells[idx];int g=ct[b][t],vs=t?td[prev]:1;'
 block=r'''
  // NAMEFIRST: smallest observed naming domain, occurrence ties, glyph id.
  // Complete coordinate order; no language score or speculative equality.
  int ng=-1,nc=84;
  for(int g=0;g<83;g++)if(occurrences[g]&&pop(d[g])>1){int c=pop(d[g]);if(c<nc||(c==nc&&(ng<0||occurrences[g]>occurrences[ng]))){ng=g;nc=c;}}
  if(ng>=0){
   namingBranches++;
   for(Bits bits=d[ng];bits;bits&=bits-1){Dom dd=d;dd[ng]=Bits(1)<<low(bits);if(dfs(idx,prev,dd,td,out))return true;}
   if(!enumerate&&dead.size()<MEMOMAX)dead.insert(move(sig));return false;
  }
'''
 assert s.count(marker)==1;s=s.replace(marker,block+marker)
 s=s.replace('  cells.clear();for(int b=', '  occurrences.fill(0);for(auto&row:ct)for(int g:row)occurrences[g]++;\n  cells.clear();for(int b=')
 s=s.replace('out<<"}\\n";return 0;', 'out<<",\\\"phase_calls\\\":"<<en.phaseCalls<<",\\\"phase_rounds\\\":"<<en.phaseRounds<<",\\\"phase_seconds\\\":"<<en.phaseSeconds<<",\\\"naming_branches\\\":"<<en.namingBranches;out<<"}\\n";return 0;')
 return s
if __name__=='__main__':(ROOT/'scripts/pm1196_solver.cpp').write_text(build_source())
