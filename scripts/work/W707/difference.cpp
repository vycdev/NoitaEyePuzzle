// Necessary difference tests. Sign symmetry halves the nonzero field.
// Route 1 starts at every possible positive difference.
// Route 2 partitions the first multiplication into exact wrap intervals,
// then tests all later constraints by precomputed cumulative products.
#include <cstdint>
#include <vector>
#include <iostream>
#include <algorithm>
#include <cassert>
using namespace std;
using I = int64_t;
I center(I x,I p) { x%=p; return min(x,p-x); }
int main() {
    I p,b; int n;
    while(cin>>p>>b>>n) {
        vector<I> a(n), prod(n);
        prod[0]=1;
        for(int k=1;k<n;k++) {
            cin>>a[k];
            prod[k]=prod[k-1]*a[k]%p;
        }
        assert(n>1 && 2*b<p);
        vector<I> direct(n), interval(n);
        direct[0]=interval[0]=2*b;
        for(I x=1;x<=b;x++) {
            I y=x;
            for(int j=1;j<n;j++) {
                y=center(a[j]*y,p);
                if(y>b) break;
                direct[j]+=2;
            }
        }
        // |a[1]x-qp|<=b with 1<=x<=b. The q=0 interval starts at 1.
        for(I q=0;q<=(a[1]*b+b)/p;q++) {
            I lo=q?(q*p-b+a[1]-1)/a[1]:1;
            I hi=min(b,(q*p+b)/a[1]);
            for(I x=lo;x<=hi;x++) {
                interval[1]+=2;
                for(int j=2;j<n;j++) {
                    I y=prod[j]*x%p;
                    if(y>b && y<p-b) break;
                    interval[j]+=2;
                }
            }
        }
        assert(direct==interval);
        for(auto v:direct) cout<<v<<' ';
        cout<<'\n';
    }
}
