// At root z, P_i + s z^(len_i-a-b) = r iff the nine points
// (z^len_i, z^b P_i) lie on a nonvertical line, allowing outliers.
// For z=1 this is horizontal equality. Repeated points count as panels.
#include "kernel.cpp"
#include <cstdint>

namespace price {
struct Lookup {
    int X[9],den[4][9];
    int prefix[9][137];
    int power[137];
    void init(const unsigned char* data,const int* n,int z){
        power[0]=1;
        for(int i=1;i<=136;i++)power[i]=power[i-1]*z%83;
        for(int i=0;i<9;i++){
            X[i]=power[n[i]];
            prefix[i][0]=0;
            for(int j=0;j<n[i];j++)
                prefix[i][j+1]=(prefix[i][j]+data[j]*power[n[i]-1-j])%83;
            data+=n[i];
        }
        for(int i=0;i<4;i++)for(int j=i+1;j<9;j++)
            den[i][j]=inv[(83+X[i]-X[j])%83];
    }
    bool check(int a,int b,const int* n,int* out) const {
        int y[9];
        for(int i=0;i<9;i++)y[i]=prefix[i][n[i]-b]-prefix[i][a];
        for(int i=0;i<4;i++){
            unsigned char hist[83]={};
            int best=0,slope=0,same=1;
            for(int j=i+1;j<9;j++){
                unsigned delta=y[i]+166-y[j];
                if(den[i][j]){
                    int k=delta*den[i][j]%83;
                    int c=++hist[k];
                    if(c>best){best=c;slope=k;}
                }else same+=delta%83==0;
            }
            if(best+same>=6){
                int s=(83-slope)*power[a]%83;
                int r=(y[i]+83*84-slope*X[i])*inv[power[b]]%83;
                out[0]=a;out[1]=b;out[2]=s;out[3]=r;
                return true;
            }
        }
        return false;
    }
};
}
extern "C" int six(const unsigned char* data,int* out,int only_a,int only_b,int only_z){
    const int n[9]={98,102,117,101,136,123,118,119,113};
    price::Lookup h;
    for(int z=1;z<=82;z++){
        if(only_z && only_z!=z)continue;
        h.init(data,n,z);
        for(int a=0;a<=96;a++){
            if(only_a>=0 && only_a!=a)continue;
            for(int b=0;b<=96-a;b++){
                if(only_b>=0 && only_b!=b)continue;
                if(h.check(a,b,n,out))return z;
            }
        }
    }
    return 0;
}
