#include "cv.cpp"
#include <random>

// The training portion determines a canonical chart. Test-only letters become gaps.
void chart(const S *z,int f,S *x){
 int name[K];fill_n(name,K,-1);
 int k=0;
 for(int j=0;j<F;j++)if(j!=f)for(int t=j*W;t<(j+1)*W;t++)if(z[t]>=0 && name[z[t]]<0)
  name[z[t]]=k++;
 for(int t=0;t<F*W;t++)x[t]=z[t]<0?-1:name[z[t]];
}
extern "C" void invariant(int n,int audit,const S *z,const uint64_t *seeds,
                           S *saved,S *panels,double *out){
 vector<Plan> plans(F);
 for(int j=0;j<F;j++)plans[j].make(seeds[j]);
 S temp[D*K],x[F*W];
 for(int i=0;i<n;i++,z+=F*W)for(int j=0;j<F;j++,out+=3){
  chart(z,j,x);
  Graph g;
  g.build(x,j);
  g.sample(plans[j],temp,i<audit);
  sums(x+j*W,temp,D,out);
  if(i<audit){
   copy_n(temp,D*K,saved);saved+=D*K;
   copy_n(x,F*W,panels);panels+=F*W;
  }
 }
}
extern "C" void simulate(int n,const int *size,const int *lens,const S *mask,const uint64_t *seeds,S *z){
 int cls[K],start[4];
 if(size[0]){
  int b=0;
  for(int j=0;j<4;j++){
   start[j]=b;
   for(int a=0;a<size[j];a++)cls[b++]=j;
  }
  assert(b==K);
 }
 for(int i=0;i<n;i++){
  mt19937_64 g(seeds[i]);
  auto index=[&](int limit){return uniform_int_distribution<int>(0,limit-1)(g);};
  for(int j=0;j<F;j++,z+=W){
   fill_n(z,W,-1);
   int a=index(K);
   for(int t=0;t<lens[j];t++){
    if(t){
     if(!size[0]){
      int b=index(K-1);a=b+(b>=a);
     }else{
      int h=cls[a];
      if(index(20)<13){
       int b=start[h]+index(size[h]-1);
       a=b+(b>=a);
      }else{
       int k=index(3);k+=k>=h;
       a=start[k]+index(size[k]);
      }
     }
    }
    if(mask[j*W+t])z[t]=a;
   }
  }
 }
}
