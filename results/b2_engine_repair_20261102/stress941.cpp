// Test-only exact legal-set replay. MODE_HEADER is the frozen repaired source.
#include MODE_HEADER
extern "C" int stress941(const int* ct,const int* keys,int n,const double* lp,
                         double bound,const int* expected,int* kept){
 for(int i=0;i<n;i++){
  const int* k=keys+8*i;int pt[1027],matched=0;double score=0;
  kept[i]=eval898(ct,nullptr,k,k[6],k[7],lp,bound,pt,&score,&matched);
  if(kept[i]&&!equal(pt,pt+1027,expected))return -1;
 }
 return 0;
}
