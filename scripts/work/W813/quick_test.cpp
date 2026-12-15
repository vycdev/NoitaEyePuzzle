#define W813_LIBRARY
#include "scan.cpp"
#include "quick.h"
#include <random>
int main(){
    mt19937_64 gen(813);
    int above=0,ambiguous=0;
    for(int trial=0;trial<50000;trial++){
        uint16_t old[N],a[N],b[N],c[N];
        const uint16_t *p[]={a,b,c};
        int total=0,reference=0;
        for(int e=0;e<N;e++){
            U z=bit(82)-1;
            for(auto dest:{old,a,b,c}){
                U x=1;
                if(gen()%100>=unsigned(trial%100)){
                    if(trial%3==0)x|=bit(2);
                    if(trial%3==1)x|=bit(23);
                    int m=gen()%82;
                    x|=bit(m)|bit(gen()%(m+1));
                }
                z&=x;
                dest[e]=packSizes(x);
            }
            int m=sizeMax(z);
            total+=240/m;
            int k=sizeMax(old[e]&a[e]&b[e]&c[e]);
            reference+=240/(k==16?82:k);
        }
        int approx=quickSum(old,p,N);
        assert(approx==reference && approx<=total);
        above+=approx>240*37;
        ambiguous+=(approx<=240*37 && total>240*37);
    }
    cout<<"50000 rows checked, "<<above<<" easy rejects, "<<ambiguous<<" need exact masks despite failing\n";
}
