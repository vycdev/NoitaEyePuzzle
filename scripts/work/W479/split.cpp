#include "cv.cpp"
extern "C" void bridge(int n,uint64_t seed,const S *z,S *saved,double *out,const S *perms,double *M){
 vector<Plan> plans(1);
 plans[0].make(seed);
 S tmp[F*W],buf[D*K];
 fill(tmp+6*W,tmp+F*W,-1);
 for(int i=0;i<n;i++,z+=F*W){
  copy_n(z,6*W,tmp);
  Graph g;
  g.build(tmp,6);
  g.sample(plans[0],buf,!i);
  for(int j=6;j<9;j++,out+=3)sums(z+j*W,buf,D,out);
  if(!i){
   copy_n(buf,D*K,saved);
   for(int m=0;m<1999;m++,perms+=K){
    for(int k=0;k<D;k++)for(int a=0;a<K;a++)buf[k*K+a]=saved[k*K+perms[a]];
    for(int j=6;j<9;j++,M+=3)sums(z+j*W,buf,D,M);
   }
  }
 }
}
