import sys;sys.dont_write_bytecode=True
from fcl1041_common import *

def port(source):
 s=source
 s=s.replace('uint8_t pull[27][27][NN];','uint8_t pull[30][30][NN];\nint readers[30],letter_at[NN];')
 s=s.replace('pos[ct[b][t]]!=3*a','pos[ct[b][t]]!=readers[a]')
 s=s.replace('pos>=3*A||pos%3','pos>=N||letter_at[pos]<0').replace('int a=pos/3;','int a=letter_at[pos];')
 s=s.replace('s.d[c][3*a]','s.d[c][readers[a]]').replace('s.d[b][3*a]','s.d[b][readers[a]]')
 s=s.replace('if(N>NN||B>BB||3*A>N||A>27)return 2;','if(N>NN||B>BB||A>N||A>30)return 2;\n fill(letter_at,letter_at+N,-1);for(int a=0;a<A;a++){readers[a]=A<=27?3*a:N*a/A;if(readers[a]>=N)return 2;letter_at[readers[a]]=a;}')
 s=s.replace('p<3*A&&p%3==0','letter_at[p]>=0')
 return s

def main():
 clock('stage1_build')
 # The census retains1030's exact prefix/forced propagation and frontier test.
 s=port((ROOT/'scripts/cl1030_roots.cpp').read_text())
 s=s.replace('set<int> survivors;','set<int> survivors;\nuint64_t death[BB][LL]{};void die(int b,int t){if(b>=0&&b<B&&t>=0&&t<LL)death[b][t]++;}')
 s=s.replace('if(pos>=N||letter_at[pos]<0)return;int a=letter_at[pos];','if(pos>=N||letter_at[pos]<0){die(b,s.t[b]);return;}int a=letter_at[pos];')
 s=s.replace('if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)return;','if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a){die(b,s.t[b]);return;}')
 s=s.replace('if(sites.empty())return;','if(sites.empty()){die(b,s.t[b]);return;}')
 s=s.replace('{prefixreject++;return;}','{prefixreject++;die(b,s.t[b]);return;}')
 s=s.replace('cout<<"{\\\"survivor_ids\\\":[";', 'cout<<"{\\\"death_histogram\\\":[";bool dhfirst=true;for(int b=0;b<B;b++)for(int t=0;t<LL;t++)if(death[b][t]){cout<<(dhfirst?"":",")<<"["<<b<<","<<t<<","<<death[b][t]<<"]";dhfirst=false;}cout<<"],\\\"survivor_ids\\\":[";')
 (ROOT/'scripts/fcl1041_roots.cpp').write_text(s)
 s=port((ROOT/'scripts/cl1031_portfolio.cpp').read_text());(ROOT/'scripts/fcl1041_portfolio.cpp').write_text(s)
 # The independently written1037 census uses its own interleaved propagator.
 s=(ROOT/'scripts/rt1037_engine.cpp').read_text().replace('Deck tables[27][27]; const Deck* active[27];','Deck tables[30][30]; const Deck* active[30];\nint reader_site[30],site_letter[MAXN];')
 s=s.replace('(s%3==0&&s/3<A)==reader','(site_letter[s]>=0)==reader')
 s=s.replace('[3*a]','[reader_site[a]]').replace('[3*j]','[reader_site[j]]')
 s=s.replace('if(N>MAXN||B>MAXB||A>27||N<3*(A-1)+1)return 2;','if(N>MAXN||B>MAXB||A>30||A>N)return 2;\n fill(site_letter,site_letter+N,-1);for(int a=0;a<A;a++){reader_site[a]=A<=27?3*a:N*a/A;if(reader_site[a]>=N)return 2;site_letter[reader_site[a]]=a;}')
 (ROOT/'scripts/fcl1041_independent.cpp').write_text(s)
 builds=[]
 for src,binary in [('fcl1041_roots.cpp','roots'),('fcl1041_portfolio.cpp','portfolio'),('fcl1041_independent.cpp','independent')]:
  p=ROOT/'scripts'/src;subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/binary)],check=True);builds.append(dict(source=pin(p),binary=pin(G/binary)))
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1031_null_kernel.cpp'),str(ROOT/'scripts/cl1031_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
 write(R/'BUILD1041.json',dict(status='BUILT_BEFORE_CONTROLS',builds=builds,model=pin(G/'models/A30_order5.bin'),port='Only reader chart/alphabet30 array dimensions; same1031root order, one-root path, cyclic .05 doubling to5s,6*depth+logP,temperature8to.4/20000,restart100000; no retuning',census='1030necessary propagation only; no naming, scoring, key output; first-contradiction counters added without changing decisions',independent='1037separately written propagation, chart-only port',threads=1))
 clock('stage1_build_complete')
if __name__=='__main__':main()
