"""One-shot reproducible task-local chronological solver construction."""
from pc1166_common import *
def main():
    p=ROOT/'scripts/pc1166_solver.cpp';s=p.read_text()
    s=s.replace('#include <fstream>','#include <fstream>\n#include <functional>')
    # Maintain each row's chronological frontier, but choose the most constrained
    # ready clock across all rows. The global domains retain every past equation.
    a=s.index(' for(int a:rankorder)consider(0,a,pop(s.B[a]),0);');b=s.index(' if(typ<0)',a)
    s=s[:a]+''' // Earliest unresolved clock of every message (body first; opening
 // equations are already globally propagated). Prefer a nearly resolved bank
 // or dial, then the most constrained ready chronological clock.
 for(int a:rankorder)consider(0,a,pop(s.B[a]),3);
 for(int p=0;p<P;p++)consider(1,p,pop(s.K[p]),5);
 for(auto &row:body){
   int choose=-1;
   for(int t=opening;t<(int)row.size();t++)if(!one(s.a[row[t]])){choose=t;break;}
   if(choose<0)for(int t=0;t<min(opening,(int)row.size());t++)if(!one(s.a[row[t]])){choose=t;break;}
   if(choose>=0){int i=row[choose];int ready=(cells[i].fixedp>=0||
     (one(s.a[cells[i].prev1])&&one(s.a[cells[i].prev2])))?0:4;
     // After one chosen body rank, finishing its pair reveals the next clock.
     int tie=(choose>opening&&one(s.a[row[choose-1]]))?-1:0;
     consider(2,i,pop(s.a[i]),ready+tie);
   }
 }
 // Completeness fallback: no unresolved cell can disappear from search.
 for(int i=0;i<N;i++)consider(2,i,pop(s.a[i]),12);
''' +s[b:]
    # Sound rank-frequency feasibility: known recovered-site count intervals
    # must overlap each possible named rank's occurrence intervals. No corpus
    # frequency is imposed as a hard condition.
    marker=' if(injective&&!matching(s.B))return false;'
    replacement=''' if(injective&&!matching(s.B))return false;
 // Frequency feasibility from exact domains, not a language threshold.
 vector<int> lower(A),upper(A),sitecount(n);
 for(int i=0;i<N;i++){
   W aa=s.a[i];while(aa){int a=first(aa);aa&=aa-1;upper[a]++;}
   if(one(s.a[i]))lower[first(s.a[i])]++;
   if(one(s.p[i])&&one(s.K[first(s.p[i])]))
     sitecount[mod(cells[i].z-first(s.K[first(s.p[i])]))]++;
 }
 for(int a=0;a<A;a++){U allow=0,dom=s.B[a];while(dom){int x=first(dom);dom&=dom-1;
   if(!injective||sitecount[x]<=upper[a])allow|=bit(x);
 }if(!cut(s.B[a],allow))return false;}
 // Joint named-rank tuples retain the emission/phase relation. On assigned
 // predecessor ranks, the chronological emission reduces immediately.
 for(auto &row:body)for(int t=opening+2;t<(int)row.size();t++){
   int i=row[t],i1=row[t-1],i2=row[t-2];
   if(!one(s.a[i1])||!one(s.a[i2]))continue;
   int p=phase(first(s.a[i1]),first(s.a[i2]));
   if(!cut(s.p[i],wb(p)))return false;
   U sites=refl(s.K[p],cells[i].z);W allowed=0,aa=s.a[i];
   while(aa){int a=first(aa);aa&=aa-1;if(s.B[a]&sites)allowed|=wb(a);}
   if(!cut(s.a[i],allowed))return false;
 }
'''
    assert marker in s;s=s.replace(marker,replacement)
    # Every assignment goes through Hall in propagate. Check time at each node,
    # including small searches and reduced one-query batches.
    s=s.replace('if((nodes%64)==0&&stop())','if(stop())')
    p.write_text(s)
    # Generic partial masks use -1 for blanks; never feed -1 to CP-SAT as a rank.
    p=ROOT/'scripts/pc1166_cp.py';s=p.read_text().replace('for v,a in zip(vs,ps):m.Add(v==a)','for v,a in zip(vs,ps):\n                if a>=0:m.Add(v==a)').replace('s.parameters.random_seed=1160','s.parameters.random_seed=1166');p.write_text(s)
    p=ROOT/'scripts/pc1166_native.py';s=p.read_text().replace('LANGUAGE1160.json','LANGUAGE1166.json');p.write_text(s)
if __name__=='__main__':main()
