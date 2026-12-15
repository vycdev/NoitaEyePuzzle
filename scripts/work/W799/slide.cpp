// Alternate W780 overlap.hpp implementation retaining each qualifying window.
// Count distinct pairs via the current forward/backward maps, with a literal tally.
#include <algorithm>
#include <cassert>
using namespace std;

extern "C" int intervals(const unsigned char* text, const int* size, int* dest, int capacity){
    const unsigned char* x[9];
    int n=0;
    for(int p=0;p<9;p++){
        x[p]=text;
        text+=size[p];
    }
    for(int i=0;i<8;i++) for(int j=i+1;j<9;j++) {
        for(int d=22-size[i];d<size[j]-21;d++) {
            if(d==0) continue;
            int a=max(21,21-d), end=min(size[i],size[j]-d);
            if(a+24>end) continue;
            int count[83]={}, f[83]={}, g[83]={};
            int distinct=0,literal=0;
            for(int b=a;b<=end;b++){
                int v=b==end?-1:x[i][b],w=b==end?-1:x[j][b+d];
                auto conflict=[&](){return (f[v] && f[v]!=w+1)||(g[w] && g[w]!=v+1);};
                if(b==end || conflict()){
                    if(b-a>=24 && b-a-distinct>=3 && literal*4<=b-a) {
                        if(n==capacity) return -1;
                        *dest++=i;*dest++=j;*dest++=d;*dest++=a;*dest++=b;
                        n++;
                    }
                    if(b==end) break;
                    while(conflict()){
                        int old=x[i][a],partner=x[j][a+d];
                        if(--count[old]==0){
                            f[old]=g[partner]=0;
                            distinct--;
                        }
                        literal-=old==partner;
                        a++;
                    }
                }
                f[v]=w+1;
                g[w]=v+1;
                distinct+=count[v]++==0;
                literal+=v==w;
            }
        }
    }
    return n;
}
