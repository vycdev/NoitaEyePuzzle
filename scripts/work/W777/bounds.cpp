// Necessary, separately optimized scalar lower bounds. No backtrace or key extraction.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int BAD=1000000, ABSENT=10000;
using Vec=vector<int>;
struct Costs { Vec miss,end; };
void lower(int& a,int b){if(b<a)a=b;}
Costs forward(const Vec& clocks,const Vec& weight){
    // State before current site = previous reader bit and remaining inclusive
    // length of the shortest unsatisfied interval. 'none' means no obligation.
    int n=int(clocks.size()),lim=n/2,none=n+1;
    Costs out{Vec(lim+1,BAD),Vec(lim+1,BAD)};
    int stride=2*(none+1);
    Vec prev((lim+1)*stride),next(prev.size());
    for(int seed=0;seed<2;seed++){
        // Minimize weight not covered. Same adjacency closure with no deadline.
        Vec dp(2*(lim+1),BAD),q(dp);
        dp[seed]=0;
        for(int i=0;i<n;i++){
            fill(q.begin(),q.end(),BAD);
            for(int j=0;j<=lim;j++){
                if(clocks[i]!=0)
                    q[2*j]=min(dp[2*j],dp[2*j+1])+weight[i];
                if(j) q[2*j+1]=dp[2*j-2];
            }
            dp.swap(q);
        }
        for(int j=0;j<=lim;j++) lower(out.miss[j],dp[2*j+seed]);
        // Only a deadline from a start before the seam can cross it.
        vector<bool> allowed(none+1,false);
        allowed[none]=true;
        for(int i=0;i<n;i++) if(clocks[i]!=ABSENT){
            int d=min(n,clocks[i])-(n-i);
            if(d>0) allowed[d]=true;
        }
        for(int d0=1;d0<=none;d0++) if(allowed[d0]){
            fill(prev.begin(),prev.end(),BAD);
            prev[d0*2+seed]=0;
            for(int i=0;i<n;i++){
                fill(next.begin(),next.end(),BAD);
                int reach=clocks[i]==ABSENT?none:min(n,clocks[i]);
                for(int j=0;j<=min(lim,(i+1)/2);j++){
                    int* src=&prev[stride*j];
                    int* dst=&next[stride*j];
                    for(int d=1;d<=none;d++){
                        int best=min(src[d*2],src[d*2+1]);
                        if(best==BAD)continue;
                        // If current slot is outside the bank, its shortest arc must be hit.
                        if(reach>0){
                            int e=min(d,reach);
                            if(e>1) lower(dst[2*(e==none?none:e-1)],best);
                            lower(dst[2*none],best+1);
                        }
                        if(j<lim&&src[2*d]<BAD){
                            if(d>1) lower(dst[stride+2*(d==none?none:d-1)+1],src[2*d]);
                            lower(dst[stride+2*none+1],src[2*d]+1);
                        }
                    }
                }
                next.swap(prev);
            }
            for(int j=0;j<=lim;j++) lower(out.end[j],prev[stride*j+2*d0+seed]);
        }
    }
    return out;
}

Costs reverse_dp(const Vec& t,const Vec& w){
    // Work counterclockwise. Distance at a site is zero for a mark there,
    // one plus the next distance otherwise, saturated at n for an empty cycle.
    int n=int(w.size()),lim=n/2;
    Costs out{Vec(lim+1,BAD),Vec(lim+1,BAD)};
    // Maximum covered weight. If slot 0 is selected, remove both neighbours.
    int total=accumulate(w.begin(),w.end(),0);
    for(int take=0;take<2;take++){
        if(take&&n<2)continue;
        if(!take&&t[0]==0)continue;
        if(take&&(t[1]==0||t[n-1]==0))continue;
        Vec x(lim+1,-BAD);
        x[take]=take*w[0];
        Vec y(x);
        bool prev_forced=false;
        for(int i=n-1-take;i>=1+take;i--){
            Vec z(lim+1,-BAD);
            if(t[i]!=0)z=x;
            if(!prev_forced)for(int j=1;j<=lim;j++)
                z[j]=max(z[j],y[j-1]+w[i]);
            prev_forced=t[i]==0;
            y.swap(x);x.swap(z);
        }
        for(int j=0;j<=lim;j++) if(x[j]>=0) lower(out.miss[j],total-x[j]);
    }
    // Array ordered by endpoint distance, successor bit, reader cardinality.
    int m=lim+1,unit=2*m;
    Vec a(unit*(n+1)),b(a.size());
    for(int first=0;first<=1;first++)for(int dist=0;dist<=n;dist++){
        if(!first && dist>=min(t[0],n) && t[0]!=ABSENT)continue;
        int goal=dist*unit+first*m;
        fill(a.begin(),a.end(),BAD);
        a[goal]=0;
        for(int i=n-1;i>=0;i--){
            fill(b.begin(),b.end(),BAD);
            for(int next=0;next<=n;next++){
                auto src=a.data()+unit*next;
                for(int mark:{0,1}){
                    int d=mark?0:min(n,next+1);
                    auto dst=b.data()+unit*d;
                    if(t[i]==ABSENT||d<min(t[i],n)){
                        for(int j=0;j<m;j++) lower(dst[j],min(src[j],src[j+m])+mark);
                    }
                    for(int j=1;j<m;j++) lower(dst[m+j],src[j-1]+mark);
                }
            }
            b.swap(a);
        }
        for(int j=0;j<m;j++) lower(out.end[j],a[goal+j]);
    }
    return out;
}
Vec combine(const Vec& a,const Vec& b){
    Vec c(a.size()+b.size()-1,BAD);
    for(int j=0;j<int(a.size());j++)for(int k=0;k<int(b.size());k++)
        lower(c[j+k],a[j]+b[k]);
    return c;
}
Costs both(const Vec& S,const Vec& t,const Vec& w){
    int n=int(S.size());
    vector<bool> seen(n,false);
    Costs res{{0},{0}};
    for(int k=0;k<n;k++)if(!seen[k]){
        Vec T,W;
        int p=k;
        do{
            assert(!seen[p]);seen[p]=true;
            T.push_back(t[p]);W.push_back(w[p]);p=S[p];
        }while(p!=k);
        auto u=forward(T,W);
        auto v=reverse_dp(T,W);
        assert(u.miss==v.miss && u.end==v.end);
        res={combine(res.miss,u.miss),combine(res.end,u.end)};
    }
    res.miss.resize(n/2+1,BAD); res.end.resize(n/2+1,BAD);
    return res;
}
Costs brute(const Vec& S,const Vec& t,const Vec& w){
    int n=int(S.size()),lim=n/2;
    Costs z{Vec(lim+1,BAD),Vec(lim+1,BAD)};
    for(int bank=0;bank<(1<<n);bank++){
        int miss=0,read=0;
        bool legal=true;
        for(int i=0;i<n;i++){
            if(bank>>i&1){
                read++;
                if(bank>>S[i]&1)legal=false;
            }else{
                miss+=w[i];if(!t[i])legal=false;
            }
        }
        if(!legal) continue;
        lower(z.miss[read],miss);
        for(int endpoints=0;endpoints<(1<<n);endpoints++){
            bool ok=true;
            for(int i=0;i<n;i++) if(!(bank>>i&1)&&t[i]!=ABSENT){
                bool touched=false;
                int p=i;
                for(int j=0;j<t[i];j++,p=S[p]) touched|=bool(endpoints>>p&1);
                ok&=touched;
            }
            if(ok)lower(z.end[read],__builtin_popcount(unsigned(endpoints)));
        }
    }
    return z;
}
int main(){
    int n;
    while(cin>>n){
        Vec s(n),t(n),w(n);
        for(auto& row:{&s,&t,&w})for(int& x:*row)cin>>x;
        assert(cin);
        Costs r=both(s,t,w);
        if(n<=8){
            auto z=brute(s,t,w);
            assert(z.miss==r.miss&&z.end==r.end);
        }
        for(int a=0;a<=n/2;a++)cout<<r.miss[a]<<" "<<r.end[a]<<" ";
        cout<<endl;
    }
}
