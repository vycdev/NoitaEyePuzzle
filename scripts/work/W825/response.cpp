#include <bitset>
#include <algorithm>
#include <vector>
using Set=std::bitset<86>;
static int move1(int a,int b,int x) {return x==a?b:x==b?a:x;}

// Each alternative has only one differing position before the final
// column. Work in the common coordinates just before the last exchanges.
extern "C" int possible(const int* center,const int* words,int count,int p,int n) {
    for(int u=0;u<83;u++) for(int v=u;v<83;v++){
        if(u==v && u)continue;
        int x[11];
        for(int i=0;i<=p;i++)x[i]=move1(u,v,center[i]);
        Set dest[3];
        bool ok=true;
        for(int j=0;j<count;j++){
            const int* w=words+11*j;
            auto fits=[&](int i,int z){
                if(w[i]>=0)return z==w[i];
                return z>=n && std::find(center+p+1,center+10,z)==center+10;
            };
            int bad=-1;
            for(int i=0;i<p;i++)if(!fits(i,x[i])){bad=x[i];break;}
            if(bad<0 && w[p]<0){dest[j].set(83+j);continue;}
            if(bad<0)bad=w[p];
            for(int r=0;r<83;r++){
                bool valid=true;
                for(int i=0;i<p;i++)if(!fits(i,move1(bad,r,x[i]))){valid=false;break;}
                if(!valid)continue;
                int out=w[p]<0?83+j:move1(bad,r,w[p]);
                if(out!=x[p])dest[j].set(out);
            }
            if(dest[j].none()){ok=false;break;}
        }
        if(!ok)continue;
        // Exact distinct-representative check for the at most three roles.
        for(int m=1;m<(1<<count);m++){
            Set choices;
            for(int i=0;i<count;i++)if(m>>i&1)choices|=dest[i];
            if(int(choices.count())<__builtin_popcount(m))ok=false;
        }
        if(ok)return 1;
    }
    return 0;
}
