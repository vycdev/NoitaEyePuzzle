// Sampled exact bit-for-bit audit of the chart-only distributive cache.
#define CD1186_LIBRARY
#include "rc1214_solver.cpp"
int main(int argc,char**argv){if(argc!=3)return 2;mt19937 rng(1214140000);long checks=0;
 for(int v=1;v<=6;v++){
  rcVariant=v;Memory en;en.r=3;en.A=27;en.init();vector<int> es;for(int e=1;e<82;e++)if(gcd(e,82)==1)es.push_back(e);
  for(int i=0;i<200;i++){
   en.key.P=vector<int>{13,17,19,23}[i/50];en.key.k=(i%50)/9;en.key.u=1+rng()%82;en.key.e=es[rng()%es.size()];en.key.c=rng()%83;en.resetmaps();
   for(int b=0;b<9;b++)for(bool post:{false,true})for(int j=0;j<en.key.P;j++){
    Bits direct=0;for(int dv=0;dv<3;dv++){auto&t=en.phaseTable(b,post,(j+dv)%en.key.P);for(int a=0;a<27;a++)direct|=Bits(1)<<t[a];}
    if(direct!=en.fastMask(b,post,j))return 3;checks++;
   }
  }
 }
 ofstream out(argv[2]);out<<"{\"status\":\"PASS\",\"variants\":6,\"fresh_tuples_each\":200,\"phase_image_checks\":"<<checks<<",\"bit_for_bit\":true,\"proof\":\"Union over27sites commutes with union over3detents; the lookup table is the image of each7site chunk under exactly the same rank and body chart permutations. Cache key is period/rank; AF image chunks reset for every u,e,c tuple.\"}\n";
}
