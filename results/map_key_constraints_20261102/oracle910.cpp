#include <algorithm>
#include <cstdint>
#include <vector>
using namespace std;
// Separate direct site predicate, all label permutations, legal banks, origins.
extern "C" void toy910(int N,int A,int m,const int*pos,const int*neg,
                       int H,const uint64_t*late,uint64_t*out){
 vector<int> loc(N); for(int i=0;i<N;i++)loc[i]=i;
 vector<int> banks;
 for(int r=0;r<(1<<N);r++){
  if(__builtin_popcount((unsigned)r)!=A)continue;
  bool ok=true;for(int p=0;p<N;p++)if((r>>p&1)&&(r>>((p+1)%N)&1))ok=false;
  if(ok)banks.push_back(r);
 }
 out[0]=out[1]=out[2]=0;
 do{for(int r:banks)for(int origin=0;origin<A;origin++){
  out[2]++;bool base=true;
  for(int c=0;c<m;c++)for(int t=0;t<5;t++){
   bool member=r>>((loc[c]-t%N+N)%N)&1;
   if(((pos[c]>>t&1)&&!member)||((neg[c]>>t&1)&&member))base=false;
  }
  if(!base)continue;out[0]++;
  bool ok=true;
  for(int c=m;c<N;c++)for(int t=0;t<N;t++)
   if((late[c]>>t&1)&&loc[c]>=H+t&&!(r>>(loc[c]-t)&1))ok=false;
  if(ok)out[1]++;
 }}while(next_permutation(loc.begin(),loc.end()));
}
// Count every possible chart by a direct permutation test, without SAT clauses.
extern "C" uint64_t chart910(int N,const int*a,const int*b,int len,int guard){
 vector<int> h(N);for(int p=0;p<N;p++)h[p]=p;uint64_t count=0;
 do{
  bool ok=true;
  for(int t=1;t<len;t++){
   bool pass=h[a[t]]==b[t];
   if(guard){
    // Replay all four branches using regular/spare images in the two frames.
    bool left=(h[a[t-1]]==b[t] && a[t-1]!=a[t] && b[t]!=b[t-1]);
    bool right=(h[a[t]]==b[t-1] && b[t-1]!=b[t] && a[t]!=a[t-1]);
    pass=pass||left||right;
   }
   if(!pass){ok=false;break;}
  }
  if(ok)count++;
 }while(next_permutation(h.begin(),h.end()));
 return count;
}
