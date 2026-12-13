// Cross-packet modular inverse replay. Evaluate all orders in parallel batches of wires.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
using namespace std;

using U=uint16_t;
constexpr int B=64;
using Lanes=array<U,B>;
int inv[10];
unsigned char input[B][1018];
Lanes raw[1018],run,best,h,ge,top;
int len[]={97,101,116,100,135,122,117,118,112};

void check(const array<int,6> &digits,int b){
    int i=0;
    for(int n:len){
        h.fill(0);
        run.fill(0);
        for(int t=0;t<n;t++,i++){
            int d=digits[t%6],m=inv[d];
            // X is congruent to c-h-b*t, 23 <= X <= 248.
            // Floor(v/83) = (25267*v)>>21 on the whole used interval.
            for(int j=0;j<B;j++){
                U x=raw[i][j]+166-h[j]-b*t;
                U v=x*m;
                U p=v-83*((25267u*v)>>21);
                U z=p*d+h[j]+b*t;
                h[j]=(25267u*z)>>21;
                run[j]=(p<30||p>=68)?run[j]+1:0;
                best[j]=max(best[j],run[j]);
            }
        }
    }
}

int main(){
    for(int i=0;i<24000;i++) assert((25267u*i>>21)==i/83);
    for(int d=1;d<=9;d++) for(int m=1;m<=82;m++) if(d*m%83==1) inv[d]=m;
    const array<int,6> natural={1,4,2,8,5,7};
    while(int count=fread(input,1018,B,stdin)){
        for(int k=0;k<1018;k++) for(int j=0;j<count;j++) raw[k][j]=input[j][k];
        best.fill(0);
        for(int b:{0,1}) check(natural,b);
        Lanes obs=best;
        top=best;
        ge.fill(1);
        array<int,6> d={8,7,5,4,2,1};
        do{
            if(d==natural) continue;
            best.fill(0);
            for(int b:{0,1}) check(d,b);
            for(int j=0;j<B;j++){
                ge[j]+=best[j]>=obs[j];
                top[j]=max(top[j],best[j]);
            }
        }while(prev_permutation(d.begin(),d.end()));
        for(int j=0;j<count;j++) printf("%d %d %d\n",obs[j],ge[j],top[j]);
    }
}
