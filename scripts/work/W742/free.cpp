// Local free-selector prefixes. Second mode reverses the map from
// name => entry set to entry => name and rebuilds each turn each time.
#include <cstdint>
#include <algorithm>
#include <cassert>
using U=unsigned __int128;
using Byte=unsigned char;

extern "C" void reach(int n,int A,int len,const Byte* src,const int* offsets,int num,
                      const Byte* k,const Byte* y,Byte* ans,int mode){
    for(int j=0;j<num;j++){
        const Byte *s=src+offsets[j];
        int i=0;
        if(!mode){
            U buckets[82]={},all=0;
            int extra=n-A,v=0;
            for(;i<len;i++){
                int x=s[i],b=(v+k[i]+y[i])%n;
                U z=U(1)<<b;
                if((all&z) && !(buckets[x]&z))break;
                if(!(all&z)&&buckets[x]&&--extra<0)break;
                buckets[x]|=z;all|=z;v=x;
            }
        }else{
            int free=n,unseen=A;
            int at[82];std::fill_n(at,n,-1);bool seen[82]={};
            for(;i<len;i++){
                int a=(k[i]+(i?s[i-1]:0))%n;
                int b=(a+y[i])%n;
                if(at[b]!=-1&&at[b]!=s[i])break;
                if(at[b]==-1)--free;
                if(!seen[s[i]])--unseen;
                if(free<unseen)break;
                at[b]=s[i];seen[s[i]]=true;
            }
        }
        ans[j]=i;
    }
}
