// Independently reconstruct full initial decks and test pre-action emissions.
// Does not include production source. Completeness check of warmup survivors.
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
extern "C" int warmcheck919(const int* cipher,const int* crib,int A,int* output){
 int bank[83];fill(bank,bank+83,-1);for(int a=0;a<A;a++)bank[83*a/A]=a;
 int length[9]={98,102,117,101,136,123,118,119,113},start[9]={};for(int b=1;b<9;b++)start[b]=start[b-1]+length[b-1];
 vector<array<int,3>> query;
 for(int i=0;i<4;i++)for(int b=0;b<9;b++){
  int want=-1;if(crib){bool all=true;int shift=0;for(int j=0;j<=i;j++)if(crib[start[b]+j]<0)all=false;
   if(all){for(int j=0;j<i;j++)shift+=crib[start[b]+j]+1;want=(crib[start[b]+i]+shift)%A;}}
  array<int,3> q={cipher[start[b]+i],i,want};if(find(query.begin(),query.end(),q)==query.end())query.push_back(q);
 }
 array<int,6> columns={0,1,2,3,4,5};int routeid=0,n=0;
 do{
  int inverse[83],at=0;for(int c:columns)for(int s=c;s<83;s+=6)inverse[s]=at++;
  for(int m=1;m<83;m++){
   int inv=1;while((inv*m)%83!=1)inv++;
   for(int off=0;off<83;off++){
    bool valid=true;
    for(auto q:query){int raw=((q[0]-off)*inv)%83;if(raw<0)raw+=83;int site=(inverse[raw]+83-q[1])%83;int a=bank[site];if(a<0||(q[2]>=0&&a!=q[2])){valid=false;break;}}
    if(valid){output[3*n]=routeid;output[3*n+1]=m;output[3*n+2]=off;n++;}
   }
  }
  routeid++;
 }while(next_permutation(columns.begin(),columns.end()));
 return n;
}
