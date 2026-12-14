// Independent W728 charge calculation. Enumerate unions first, then their pairings.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
using namespace std;

using Edge = pair<int,int>;
struct Phase {
    set<Edge> seen;
    int duplicate = 0;
    int shared_in[83][83]{}, shared_out[83][83]{};
    bool has[83][83]{};
    void read(int n) {
        int count, a, b;
        cin >> count;
        while(count--) {
            cin >> a >> b;
            assert(a != b && a >= 0 && b >= 0 && a < n && b < n);
            has[a][b] = true;
            if(!seen.insert({a,b}).second) duplicate++;
        }
        // Count wedges by joining edge lists at the origin and destination.
        for(auto x : seen) for(auto y : seen) if(x != y) {
            if(x.first == y.first) shared_in[x.second][y.second]++;
            if(x.second == y.second) shared_out[x.first][y.first]++;
        }
    }
    int score(int a,int b,int c,int d) const {
        // With overlap b=c, three distinct points and all three cross edges.
        int r = duplicate + shared_out[a][b] + shared_out[c][d];
        r += shared_in[a][c] + shared_in[a][d] + shared_in[b][d];
        if(b!=c) r += shared_in[b][c];
        int u[4] = {a,b,d,c};
        int m = b==c ? 3 : 4;
        int e=0;
        for(int i=0;i<m;i++) for(int j=0;j<m;j++) e+=has[u[i]][u[j]];
        return r + max(0,min(e,8)-2);
    }
};
int main(){
    int n;
    while(cin>>n) {
        assert(n>=3 && n<=83);
        Phase l, r;
        l.read(n); r.read(n);
        long long count=0;
        int best=0;
        auto test=[&](int a,int b,int c,int d) {
            best=max(best,l.score(a,b,c,d)+r.score(a,b,c,d)); count++;
        };
        for(int a=0;a<n;a++) for(int b=a+1;b<n;b++) for(int c=b+1;c<n;c++) {
            test(a,b,b,c); test(b,a,a,c); test(a,c,c,b);
            for(int d=c+1;d<n;d++) {
                test(a,b,c,d); test(a,c,b,d); test(a,d,b,c);
            }
        }
        cout<<count<<" "<<best<<"\n";
    }
}
