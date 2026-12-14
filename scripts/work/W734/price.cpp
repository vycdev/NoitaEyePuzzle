// Fractional packing for n cards. Revised simplex starts with singletons.
// Numeric pivots supply only a proposal. Python verifies a rational dual.
#include <vector>
#include <array>
#include <numeric>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <cassert>
using namespace std;

using Col=vector<int>;
using Vec=vector<double>;
constexpr double eps=1e-8;

struct Relax {
    vector<Col> a;
    int n,m;
    Vec value,shadow;
    vector<Vec> inv;
    Col ids;
    int pivots=0;
    void solve() {
        inv.assign(n,Vec(n+1));
        ids.resize(n);
        value.assign(m,0.0);
        shadow.assign(n,0.0);
        for(int i=0;i<n;++i) {
            assert(a[i]==Col{i});
            inv[i][i+1]=inv[i][0]=1;
            ids[i]=i;
        }
        Vec dir(n);
        while(pivots<5000) {
            fill(shadow.begin(),shadow.end(),0);
            for(int i=0;i<n;++i) for(int j=0;j<n;++j)
                shadow[j]+=inv[i][j+1]*(int(a[ids[i]].size())-1);
            int enter=-1;
            double gain=eps;
            for(int j=0;j<m;++j) {
                double d=double(a[j].size())-1;
                for(int u:a[j]) d-=shadow[u];
                if(d>gain) {gain=d;enter=j;}
            }
            if(enter<0) {
                for(int i=0;i<n;i++) value[ids[i]]=inv[i][0];
                return;
            }
            int leave=-1;
            for(int i=0;i<n;i++) {
                dir[i]=0;
                for(int x:a[enter]) dir[i]+=inv[i][x+1];
                if(dir[i]<=eps) continue;
                if(leave==-1) {leave=i;continue;}
                for(int j=0;j<=n;j++) {
                    double diff=inv[i][j]/dir[i]-inv[leave][j]/dir[leave];
                    if(diff<-eps) {leave=i;break;}
                    if(diff>eps) break;
                }
            }
            assert(leave>=0);
            for(double& x:inv[leave]) x/=dir[leave];
            for(int i=0;i<n;i++) if(i!=leave && abs(dir[i])>1e-12)
                for(int j=0;j<=n;j++) inv[i][j]-=dir[i]*inv[leave][j];
            ids[leave]=enter;
            ++pivots;
        }
    }
};

int main() {
    ios::sync_with_stdio(false);
    cout<<setprecision(16);
    while(1) {
        Relax r;
        if(!(cin>>r.n>>r.m)) return 0;
        r.a.resize(r.m);
        for(auto& c:r.a) {
            int k;cin>>k;
            c.resize(k);
            for(int& i:c) cin>>i;
        }
        r.solve();
        cout<<r.pivots<<"\n";
        for(auto v:r.shadow) cout<<v<<" ";
        cout<<"\n";
        for(auto v:r.value) cout<<v<<" ";
        cout<<endl;
    }
}
