"""Task-owned exact chain-support engine and diagnostic-only OLD/PM copies."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def instrument(s):
 s=s.replace(' long branches=0,',' long maxDepth=0;chrono::steady_clock::time_point lastProgress{};\n long branches=0,')
 s=s.replace('  if((++branches&255)==0)check();','''  maxDepth=max(maxDepth,(long)idx);
  if((++branches&255)==0){check();auto now=chrono::steady_clock::now();if(now-lastProgress>chrono::seconds(10)){lastProgress=now;cerr<<"PROGRESS depth="<<maxDepth<<" nodes="<<nodes<<" branches="<<branches<<" globals="<<globals<<endl;}}''')
 s=s.replace('out<<"}\\n";return 0;', 'out<<",\\\"max_depth\\\":"<<en.maxDepth;out<<"}\\n";return 0;')
 # Time checks do not alter domains, branch order, or pruning.
 s=s.replace('for(int pass=0;pass<8;pass++){','for(int pass=0;pass<8;pass++){check();')
 return s

def build():
 s=(ROOT/'scripts/pm1196_solver.cpp').read_text().replace('pm1196_afhost.cpp','m6e1202_afhost.cpp')
 lo=s.index(' // M1\'s clock');hi=s.index(' string signature',lo)
 chain=r'''
 // Exact forward/backward support on a relaxed body chain. A state retains
 // (letter a, reusable tau[a]); an edge retains incoming tau and hence phase.
 // Shared naming domains and shared tau domains couple all body chains.
 // Nonadjacent uses are relaxed until DFS assigns them; this is pruning,
 // never a claim that chain support alone solves the entire puzzle.
 bool propagate(int idx,int prev,Dom& d,array<int,27>& td,vector<unsigned>& ad){
  auto tick=chrono::steady_clock::now();phaseCalls++;
  const unsigned AA=(1u<<A)-1;int n=cells.size();ad.assign(n,AA);
  for(int z=0;z<n;z++){auto[b,t]=cells[z];int cr=known(b,t);if(cr>=0)ad[z]=1u<<cr;if(z<idx)ad[z]&=1u<<letters[z];}
  if(overprune&&n)ad[0]&=~1u;
  vector<array<unsigned,6>> ca(n),fw(n),bw(n);
  bool changed=true;
  while(changed){
   check();phaseRounds++;changed=false;auto old=d;if(!singleton(d))return false;if(old!=d)changed=true;
   int first=0;
   while(first<n){
    int last=first+1;while(last<n&&cells[last].second)last++;
    for(int z=first;z<last;z++){
     auto[b,t]=cells[z];int g=ct[b][t];ca[z].fill(0);fw[z].fill(0);
     for(int v=0;v<r;v++){
      unsigned pp=t?fw[z-1][v]:0;if(t?!pp:v!=0)continue;
      const auto&T=at(b,t,v);
      for(unsigned aa=ad[z];aa;aa&=aa-1){
       int a=__builtin_ctz(aa);unsigned bit=1u<<a;if(!((d[g]>>T[a])&1))continue;
       for(int w=0;w<r;w++)if(td[a]>>w&1){
        if(!t||(pp&~bit)||(w==v&&(pp&bit))){ca[z][v]|=bit;fw[z][w]|=bit;}
       }
      }
     }
     unsigned any=0;for(int w=0;w<r;w++)any|=fw[z][w];if(!any)return false;
    }
    bw[last-1]=fw[last-1];
    for(int z=last-1;z>first;z--){
     bw[z-1].fill(0);
     for(int v=0;v<r;v++){
      unsigned pp=fw[z-1][v];if(!pp)continue;
      for(unsigned aa=ca[z][v];aa;aa&=aa-1){
       int a=__builtin_ctz(aa);unsigned bit=1u<<a;int ws=0;
       for(int w=0;w<r;w++)if((td[a]>>w&1)&&(bw[z][w]&bit))ws|=1<<w;
       if(ws){bw[z-1][v]|=pp&~bit;if(ws>>v&1)bw[z-1][v]|=pp&bit;}
      }
     }
     unsigned any=0;for(int v=0;v<r;v++)any|=bw[z-1][v];if(!any)return false;
    }
    for(int z=first;z<last;z++){
     auto[b,t]=cells[z];int g=ct[b][t];unsigned na=0;Bits sites=0;array<int,27> tauSupport{};
     for(int v=0;v<r;v++){
      unsigned pp=t?bw[z-1][v]:0;if(t?!pp:v!=0)continue;
      const auto&T=at(b,t,v);
      for(unsigned aa=ca[z][v];aa;aa&=aa-1){
       int a=__builtin_ctz(aa);unsigned bit=1u<<a;
       for(int w=0;w<r;w++)if((td[a]>>w&1)&&(bw[z][w]&bit)&&(!t||(pp&~bit)||(w==v&&(pp&bit)))){
        na|=bit;sites|=Bits(1)<<T[a];tauSupport[a]|=1<<w;
       }
      }
     }
     na&=ad[z];Bits nd=d[g]&sites;if(!na||!nd)return false;
     if(na!=ad[z]){ad[z]=na;changed=true;}if(nd!=d[g]){d[g]=nd;changed=true;}
     if(__builtin_popcount(na)==1){int a=__builtin_ctz(na),nv=td[a]&tauSupport[a];if(!nv)return false;if(nv!=td[a]){td[a]=nv;changed=true;}}
    }
    first=last;
   }
  }
  array<int,83>q;bool ok=match(d,q);phaseSeconds+=chrono::duration<double>(chrono::steady_clock::now()-tick).count();return ok;
 }
'''
 s=s[:lo]+chain+s[hi:]
 # Retain OLD chronological branching: PM's name-first experiment is kept
 # as a separate matched engine, so C adds chain support to the OLD order.
 lo=s.index('  // NAMEFIRST:');hi=s.index('  auto [b,t]=cells[idx];',lo);s=s[:lo]+s[hi:]
 s=s.replace('bool overprune=false;','int overprune=0;').replace('if(overprune&&n)ad[0]&=~1u;','if(overprune==1&&n)ad[0]&=~1u;\n  if(overprune==2)td[0]=0;')
 (ROOT/'scripts/m6e1202_c.cpp').write_text(instrument(s))
 for engine in('old','pm'):
  p=ROOT/f'scripts/m6e1202_{engine}.cpp';source=ROOT/('scripts/pm1196_baseline.cpp'if engine=='old'else'scripts/pm1196_solver.cpp');p.write_text(instrument(source.read_text().replace('pm1196_afhost.cpp','m6e1202_afhost.cpp')))
if __name__=='__main__':build()
