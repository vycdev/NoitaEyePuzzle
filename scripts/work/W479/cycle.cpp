#include "cv.cpp"
// Each incidence at a has desired section h[b]+delta (mod four).
struct Cyclic {
 vector<pair<int,int>> nb[K];
 int freq[K]={},A[K][K]={};
 void build(const S *z,int omit){
  for(int j=0;j<F;j++,z+=W)if(j!=omit){
   for(int t=0;t<W;t++)if(z[t]>=0){
    int a=z[t];
    freq[a]++;
    if(t && z[t-1]>=0){
     int b=z[t-1];assert(a!=b);
     A[a][b]++;A[b][a]++;
     nb[a].emplace_back(b,1);
     nb[b].emplace_back(a,3);
    }
   }
  }
 }
 int energy(const S *h){
  int m=0;
  for(int a=0;a<K;a++)for(auto [b,d]:nb[a])if(d==3)m+=h[b]==(h[a]+1)%4;
  return m;
 }
 void sample(const Plan &p,S *save,bool audit){
  for(int j=0;j<B;j++){
   S h[K];copy_n(p.init[j],K,h);
   int votes[K][4]={};
   for(int a=0;a<K;a++)for(auto [b,d]:nb[a])votes[a][(h[b]+d)%4]++;
   int m=energy(h);
   for(int t=0;t<L;t++){
    auto s=p.steps[j][t];
    int a=s.a,b=s.b,x=h[a],y=h[b];
    if(x!=y){
     // An edge between the swapped ranks loses its old credit twice.
     // Restore the sum of its before/after credits (one iff adjacent sections).
     int gain=votes[a][y]-votes[a][x]+votes[b][x]-votes[b][y]+A[a][b]*((x^y)&1);
     if(gain+s.loss>=0){
      m+=gain;
      swap(h[a],h[b]);
      for(auto [k,d]:nb[a]){votes[k][(x+4-d)%4]--;votes[k][(y+4-d)%4]++;}
      for(auto [k,d]:nb[b]){votes[k][(y+4-d)%4]--;votes[k][(x+4-d)%4]++;}
     }
    }
    if(t>=L/2 && (t+1)%Q==0){
     if(audit)assert(m==energy(h));
     for(int i=0;i<K;i++)*save++=freq[i]?h[i]:-1;
    }
   }
  }
 }
};
extern "C" void cycle(int n,int audit,const S *z,const uint64_t *seeds,S *saved,double *out){
 vector<Plan> plans(F);
 for(int j=0;j<F;j++)plans[j].make(seeds[j]);
 S temp[D*K];
 for(int i=0;i<n;i++,z+=F*W)for(int j=0;j<F;j++,out+=3){
  Cyclic g;
  g.build(z,j);
  g.sample(plans[j],temp,i<audit);
  if(i<audit){copy_n(temp,D*K,saved);saved+=D*K;}
  const S *v=z+j*W;
  sums(v,temp,D,out);
  int actual=0,expected=0,names=0;
  for(int u=0;u<D;u++){
   S *h=temp+u*K;
   int m[4]={};
   for(int t=0;t<W;t++)if(v[t]>=0 && h[v[t]]>=0){
    if(!u)names++;
    m[h[v[t]]]++;
    if(t && v[t-1]>=0 && h[v[t-1]]>=0)actual+=h[v[t]]==(h[v[t-1]]+1)%4;
   }
   for(int a=0;a<4;a++)expected+=m[a]*m[(a+1)%4];
  }
  out[0]=(actual-out[1]*expected/(names*(names-1)))/D;
 }
}
