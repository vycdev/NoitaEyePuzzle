// For multiplication, start at the last draw and undo successive updates.
#include <cstdint>
#include <iostream>
#include <vector>
#include <cassert>
using namespace std;
using I=int64_t;
I power(I a,I e,I p) {
    I v=1;
    while(e) { if(e&1) v=v*a%p; e/=2; a=a*a%p; }
    return v;
}
template<I M> void trial(I prime,I g) {
    const I p=M?M:prime;
    I z[2][25],f[2]={1,1},rev[12];
    for(int w=0;w<2;w++) {
        for(int i=0;i<25;i++) {
            cin>>z[w][i];
            if(i<24) f[w]=g*f[w]%p*z[w][i]%p;
        }
    }
    for(int j=1;j<12;j++) {
        assert(z[0][24-j]==z[1][24-j]);
        rev[j]=power(g*z[0][24-j]%p,p-2,p);
    }
    I e=f[0]*power((f[1]+p-f[0])%p,p-2,p)%p;
    assert(e && f[0]!=f[1]);
    for(int mod=0;mod<2;mod++) {
        vector<I> count(13);
        count[12]=p-1;
        for(I v=mod?82:1;v<=(mod?p-2:(p-1)/81);v+=mod?82:1) {
            I x=e*v%p,y=(x+v)%p;
            for(int j=0;j<12;j++) {
                if(j) {x=x*rev[j]%p; y=y*rev[j]%p;}
                if(mod ? (x-y)%82!=0 : (162*x/p+1)/2!=(162*y/p+1)/2) break;
                count[11-j]+=2;
            }
        }
        for(I v:count) cout<<v<<' ';
    }
    cout<<'\n';
}
int main() {
    I p,g;
    while(cin>>p>>g) {
        if(p==2147483647) trial<2147483647>(p,g);
        else trial<0>(p,g);
    }
}
