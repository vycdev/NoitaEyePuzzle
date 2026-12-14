// Enumerate the displacements and schedules allowed by a common but
// arbitrarily varying choice of which observed index enters the multiplier.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <iostream>
using namespace std;
using I=int64_t;
I inv(I a,I m) {return a==1?1:m-m/a*inv(m%a,m)%m;}
template<I M> struct Switch {
    I p,b,mult[11][4],reverse[11][4];
    int n,k;
    I visit(I x,int i) const {
        if(i==n) return 1;
        I total=0;
        for(int j=0;j<k;j++) {
            I y=mult[i][j]*x%(M?M:p);
            if(y<=b || y>=p-b) total+=visit(y,i+1);
        }
        return total;
    }
    I undo(I x,int i) const {
        if(!i) return 1;
        I total=0;
        for(int j=k-1;j>=0;j--) {
            I y=reverse[i-1][j]*x%(M?M:p);
            y=min(y,p-y);
            if(y<=b) total+=undo(y,i-1);
        }
        return total;
    }
    void both(I prime,I g,int len,int width) {
        p=prime; n=len; k=width;
        assert(0<k && k<=4 && n<=11);
        for(int i=0;i<n;++i) for(int j=0;j<k;++j) {
            I z; cin>>z;
            mult[i][j]=g*z%p;
            reverse[i][j]=inv(g,p)*inv(z,p)%p;
            assert(mult[i][j]*reverse[i][j]%p==1);
        }
        for(I bound:{(p-1)/81,(p-2)/82}) {
            b=bound;
            I f=0,r=0;
            for(I x=1;x<=b;x++) f+=visit(x,0);
            for(I x=b;x>0;x--) r+=undo(x,n);
            assert(f==r);
            cout<<2*f<<' ';
        }
        cout<<'\n';
    }
};
int main(){
    I p,g;
    int n,k;
    while(cin>>p>>g>>n>>k) {
        if(p==2147483647) Switch<2147483647>().both(p,g,n,k);
        else Switch<0>().both(p,g,n,k);
    }
}
