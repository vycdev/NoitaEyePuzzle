#define CD1186_LIBRARY
#include "bp1206_solver3.cpp"
int main(int argc,char**argv){
 if(argc!=3)return 2;int name=stoi(argv[1]);ofstream o(argv[2]);Fast en;en.name=name;en.init();en.buildLut();en.r=3;for(int b=0;b<9;b++)en.offsets[b]=b<5?vector<int>{0,1,2,3}:vector<int>{0};mt19937 rng(1206106000+name);long accepted=0,randomRejected=0,randomTested=0;
 int lens[9]={98,102,117,101,136,123,118,119,113};vector<int>ee;for(int e=1;e<82;e++)if(gcd(e,82)==1)ee.push_back(e);
 for(int z=0;z<200;z++){
  Key k;k.P=vector<int>{13,17,19,23}[rng()%4];k.k=rng()%16;k.u=1+rng()%82;k.e=ee[rng()%ee.size()];k.c=rng()%83;for(int b=0;b<9;b++)k.o[b]=b<5?rng()%4:0;
  array<int,27>tau;for(int&t:tau)t=rng()%3;array<int,83>sigma;iota(sigma.begin(),sigma.end(),0);shuffle(sigma.begin(),sigma.end(),rng);en.ct.clear();
  for(int b=0;b<9;b++){vector<int>row;int prev=-1;for(int t=0;t<lens[b];t++){int a=rng()%27,h=mod((t<49?t:t-en.align[b]+k.o[b])+(t?tau[prev]:0),k.P)+k.P*k.k,x=(k.u*en.powers[k.e][a]+k.c)%83,g=en.ranks[h][x];if(t>=49)g=en.charts[b][g];row.push_back(sigma[g]);prev=a;}en.ct.push_back(row);}
  auto test=[&](const Key&q){en.key=q;en.siteMask=0;for(int a=0;a<27;a++)en.siteMask|=Bits(1)<<((q.u*en.powers[q.e][a]+q.c)%83);for(int i=0;i<12;i++)en.chunks[i]=(unsigned)(en.siteMask>>(7*i))&127;en.prepareGroups(q.P);Dom d;d.fill(ALL83);return en.prefilter(d);};
  if(!test(k))return 10;accepted++;
  for(int j=0;j<20;j++){Key q=k;q.u=1+rng()%82;q.e=ee[rng()%ee.size()];q.c=rng()%83;q.k=rng()%16;randomTested++;randomRejected+=!test(q);}
 }
 o<<"{\"status\":\"PASS\",\"fresh_plants\":"<<accepted<<",\"planted_rejected\":0,\"random_tuples\":"<<randomTested<<",\"random_rejected\":"<<randomRejected<<",\"rejection_rate\":"<<double(randomRejected)/randomTested<<"}\n";
}
