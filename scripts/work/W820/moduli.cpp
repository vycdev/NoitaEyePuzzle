#include "graphs.hpp"
#include <map>

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Case a;
    int k;
    while(cin>>k && read(a)){
        List widths(k);
        for(int& x:widths)cin>>x;
        int n=a.n,L=a.L;
        assert(L<63);
        vector<vector<Visit>> by(n);
        for(auto v:a.rows)by[v.y].push_back(v);
        U bits=(U(1)<<L)-1;
        vector<vector<U>> open(84,vector<U>(n,bits));
        // Which moduli make an observed pair collide?
        for(int y=0;y<n;y++){
            auto &ts=by[y];
            for(int i=0;i<int(ts.size());i++)for(int j=0;j<i;j++){
                auto u=ts[i],v=ts[j];
                if(u.s==v.s)continue;
                int gap=abs(u.x-v.x);
                U allowed=1;
                for(int m=2;m<=L;m++){
                    int x=(U(2*(m-a.R))*u.s+U(a.R)*a.p)/(2*U(a.p));
                    int z=(U(2*(m-a.R))*v.s+U(a.R)*a.p)/(2*U(a.p));
                    if(x==z)allowed|=U(1)<<(m-1);
                }
                if(!gap)for(int q=1;q<=a.q;q++)open[q][y]&=allowed;
                else for(int q=1;q*q<=gap;q++)if(gap%q==0){
                    if(q<=a.q)open[q][y]&=allowed;
                    if(gap/q<=a.q)open[gap/q][y]&=allowed;
                }
            }
        }
        // Independent scan per q. Only repeated classes can remove sizes.
        for(int q=1;q<=a.q;q++){
            for(int y=0;y<n;y++){
                int lo[83],hi[83]{};
                int repeat[83],nr=0;
                for(auto v:by[y]){
                    int h=v.x%q;
                    if(hi[h]==0)hi[h]=lo[h]=v.s;
                    else{
                        if(hi[h]==lo[h] && v.s!=lo[h])repeat[nr++]=h;
                        hi[h]=max(hi[h],v.s);lo[h]=min(lo[h],v.s);
                    }
                }
                U good=bits;
                for(int i=0;i<nr;i++){
                    int h=repeat[i];
                    for(U f=good&~U(1);f;f&=f-1){
                        int m=__builtin_ctzll(f)+1;
                        if(bin(lo[h],m,a.p,a.R)!=bin(hi[h],m,a.p,a.R))good&=~(U(1)<<(m-1));
                    }
                }
                assert(good==open[q][y]);
            }
            for(int A:widths){
                List caps(n);
                int maxm=n+1-A;
                for(int y=0;y<n;y++)caps[y]=64-__builtin_clzll(open[q][y]&((U(1)<<maxm)-1));
                sort(caps.begin(),caps.end());
                int lo=0;
                for(int i=0;i<n;i+=caps[i])++lo;
                List dp(n+1,n);
                dp[0]=0;
                for(int i=0;i<n;i++)
                    for(int t=i+1;t<=min(n,i+caps[i]);t++)dp[t]=min(dp[t],dp[i]+1);
                assert(dp[n]==lo);
                cout<<lo<<' ';
            }
        }
        cout<<'\n';
    }
}
