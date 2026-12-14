#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
using namespace std;
using I=int64_t;
constexpr I p=2147483647;
I step(I x){
    I y=16807*(x%127773)-2836*(x/127773);
    return y>0?y:y+p;
}
I jump(I s,int t){
    I u=1407677000;
    while(t){if(t&1)s=s*u%p;u=u*u%p;t/=2;}
    return s;
}
template<int n,int size>
int count_hits(I *s, const int (&v)[size]){
    // Scan directly without the production pair table. Compare to the
    // requested digits against all three conventions at once.
    int matches=0;
    for(int t=-2048;t<=2048;t++)for(int d:{-1,1}){
        bool f=true,r=true,b=true;
        for(int i=0;i<size && (f||r||b);i++){
            I x=s[t+i*d];
            f&=int(n*(double(x)/p))==v[i];
            r&=int((n-1)*(double(x)/p)+0.5)==v[i];
            b&=int(n*(double(x)*4.656612875e-10))==v[i];
        }
        matches+=f||r||b;
    }
    return matches;
}
int main(){
    int counts[9],header[]={66,5};
    for(int& v:counts){cin>>v;v-=4;}
    mt19937 gen(67305);
    for(int i=0;i<20000;i++){
        I s;
        do{s=gen();}while(s>=2*(p-1));
        s=i?1+s%(p-1):234899046;
        I y[4113];
        I x=jump(s,2056);
        for(auto& u:y){u=x;x=step(x);}
        assert(y[2056]==s);
        cout<<count_hits<83>(y+2056,header)<<" "<<count_hits<3>(y+2056,counts)<<"\n";
    }
}
