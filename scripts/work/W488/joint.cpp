// Two routes for 45-symbol containment. NEON fast path on arm64.
// Each search uses only relative sets, never estimates a primer.
#include <iostream>
#include <cassert>
#include <algorithm>
#include <array>
#include <vector>
#include <chrono>
#include <map>
#include <string>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
using B=unsigned __int128;
using Rows=vector<vector<int>>;
constexpr B FULL=(B(1)<<83)-1;
int wt(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int mod(int x){return (x%83+83)%83;}
struct Set {
    int id;
    B present=0;
    B holes=FULL;
    int pivot=-1;
    array<B,96> masks;
    void fill(bool inverse){
        if(!inverse){
            for(int j=0;j<83;j++)masks[j]=((present<<j)&FULL)|(present>>(83-j));
        }else{
            B v=holes;
            for(int j=0;j<83;j++){
                masks[j]=v;
                v=(v>>1)|((v&1)<<82);
            }
        }
        // Padding is always rejected at the 45/38 thresholds.
        for(int j=83;j<96;j++)masks[j]=inverse?0:FULL;
    }
};

template<bool H> inline B combine(B a,B b){return H?a&b:a|b;}
#ifdef __aarch64__
// Horizontally sum 16 byte population counts for each of 16 masks.
template<bool H> inline uint8x16_t hits(const B* p,B x){
    uint8x16_t t[16];
    #pragma clang loop unroll(full)
    for(int i=0;i<16;i++)
        t[i]=vcntq_u8(vreinterpretq_u8_p128(combine<H>(x,p[i])));
    #pragma clang loop unroll(full)
    for(int i=0;i<8;i++) t[i]=vpaddq_u8(t[2*i],t[2*i+1]);
    #pragma clang loop unroll(full)
    for(int i=0;i<4;i++) t[i]=vpaddq_u8(t[2*i],t[2*i+1]);
    auto counts=vpaddq_u8(vpaddq_u8(t[0],t[1]),vpaddq_u8(t[2],t[3]));
    return H?vcgeq_u8(counts,vdupq_n_u8(38)):vcleq_u8(counts,vdupq_n_u8(45));
}
#endif
struct Problem {
    vector<Set> groups;
    long long count=0;
    Clock::time_point deadline;

    template<bool H> int walk(int i,B mask){
        if(i==int(groups.size()))return 1;
        if(++count>20000000 || (count%32768==0 && Clock::now()>deadline))return -1;
        const B* p=groups[i].masks.data();
#ifdef __aarch64__
        for(int j=0;j<96;j+=16){
            auto ok=hits<H>(p+j,mask);
            if(!vmaxvq_u8(ok))continue;
            // Each accepted lane produces a nibble of set bits.
            uint64_t bits=vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(ok),4)),0);
            while(bits){
                int z=__builtin_ctzll(bits)/4;
                int ans=walk<H>(i+1,combine<H>(mask,p[j+z]));
                if(ans)return ans;
                bits&=~(uint64_t(15)<<(4*z));
            }
        }
#else
        for(int j=0;j<83;j++){
            B v=combine<H>(mask,p[j]);
            if(H?wt(v)>=38:wt(v)<=45){
                int ans=walk<H>(i+1,v);
                if(ans)return ans;
            }
        }
#endif
        return 0;
    }
    int check(long long &work){
        sort(groups.begin(),groups.end(),[](auto const& x,auto const& y){
            return wt(x.present)==wt(y.present)?x.id<y.id:wt(x.present)>wt(y.present);});
        for(auto& g:groups)g.fill(false);
        count=0;
        int a=wt(groups[0].present)>45?0:walk<false>(1,groups[0].present);
        work+=count;
        if(a<0)return a;
        for(auto& g:groups)g.fill(true);
        count=0;
        int b=wt(groups[0].holes)<38?0:walk<true>(1,groups[0].holes);
        work+=count;
        if(b<0)return b;
        assert(a==b);
        return a;
    }
};
Problem build(const Rows& rows,string k,int r,int b,int d,Clock::time_point end,bool plant=false){
    int m=k.size();
    map<int,Set> bins;
    B known=0;
    for(const auto& c:rows){
        int q[16]={};
        for(int t=0;t<int(c.size());t++){
            int i=t%m;
            q[i]=t<m?c[t]:mod(c[t]-b*c[t-1]-d*c[t-m]+r*q[i]);
            if(t<3*m)continue;
            int id=128*(t/m)+k[i];
            auto& g=bins[id];
            g.id=id;
            g.present|=B(1)<<q[i];
            // Use q_t=c_t+sum r^j [(r-d)c_{t-(j+1)m} - b c_{t-jm-1}].
            int x=c[t],power=1;
            for(int j=t;j>=m;j-=m){
                x=mod(x+power*((r-d)*c[j-m]-b*c[j-1]));
                power=mod(power*r);
            }
            assert(x==q[i]);
            if(g.pivot<0)g.pivot=x;
            g.holes&=~(B(1)<<mod(x-g.pivot));
            if(plant){
                int v=k[i]-65;
                for(int j=1;j<=t/m;j++)v=mod(v*r+7*j+k[i]);
                known|=B(1)<<mod(q[i]+v);
            }
        }
    }
    if(plant)assert(wt(known)<=30);
    Problem prob;
    prob.deadline=end;
    for(auto &e:bins){
        Set& g=e.second;
        assert(wt(g.holes)+wt(g.present)==83);
        prob.groups.push_back(g);
    }
    return prob;
}
void finite(Clock::time_point end){
    for(int n=12;n<40;n++){
        Problem prob;
        prob.deadline=end;
        for(int j=0;j<3;j++){
            Set a;
            a.id=j;
            for(int t=0;t<n;t++){
                int x=mod(t*t*(n+j)+t+3*j);
                a.present|=B(1)<<x;
                a.holes&=~(B(1)<<x);
            }
            a.fill(false);
            prob.groups.push_back(a);
        }
        int lo=83;
        auto& g=prob.groups;
        for(int u=0;u<83;u++)for(int v=0;v<83;v++)
            lo=min(lo,wt(g[0].present|g[1].masks[u]|g[2].masks[v]));
        long long w=0;
        assert(prob.check(w)==int(lo<=45));
    }
#ifdef __aarch64__
    for(int n=0;n<=83;n++){
        B x=(B(1)<<n)-1;
        B p[16];
        for(int i=0;i<16;i++)p[i]=((x<<(5*i))|(x>>(83-5*i)))&FULL;
        uint8_t u[16],h[16];
        vst1q_u8(u,hits<false>(p,x));
        vst1q_u8(h,hits<true>(p,x));
        for(int i=0;i<16;i++){
            assert(bool(u[i])==(wt(p[i]|x)<=45));
            assert(bool(h[i])==(wt(p[i]&x)>=38));
        }
    }
#endif
}
int main(int argc,char **argv){
    auto start=Clock::now(),end=start+chrono::minutes(65);
    finite(end);
    int parity=stoi(argv[1]);
    int n;
    cin>>n;
    Rows rows(n);
    for(auto &c:rows){
        int l;
        cin>>l;
        c.resize(l);
        for(auto &x:c)cin>>x;
    }
    for(string k:{"SANGUINARIUM","SANGUISEXSANGUIS"}){
        for(int lang=0;lang<2;lang++){
            string book;cin>>book;
            for(int r=0;r<83;r++){
                Rows enc;
                int i=0,m=k.size();
                for(auto& row:rows){
                    vector<int> c,p;
                    for(int t=0;t<int(row.size());t++){
                        int x=book.at(i++)-'A';
                        p.push_back(x);
                        c.push_back(mod(t<m?x-(k[t]-65):x+19*c.back()+37*c[t-m]-r*p[t-m]-7*(t/m)-k[t%m]));
                    }
                    enc.push_back(c);
                }
                build(enc,k,r,19,37,end,true);
            }
        }
    }
    for(int d=0;d<83;d++)if(d==0||d%2==parity){
        for(string k:{"SANGUISEXSANGUIS","SANGUINARIUM"}){
            long long work=0;
            int counts[3]={};
            for(int b=0;b<83;b++)for(int r=0;r<83;r++){
                if(d==0 && b%2!=parity)continue;
                if(Clock::now()>end){counts[0]++;continue;}
                auto prob=build(rows,k,r,b,d,end);
                counts[prob.check(work)+1]++;
            }
            cout<<d<<" "<<k.size()<<" "<<work;
            for(int x:counts)cout<<" "<<x;
            cout<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
        }
    }
}
