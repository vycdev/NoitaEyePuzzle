// W809 decision only. Two constructions of the relative-correction tables.
// Route 0 intersects arc-pair masks. Route 1 scans complementary gaps in order.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
#include <array>
using namespace std;
#ifdef ALL_SIZES
using Mask=__uint128_t;
const int K=82;
#else
using Mask=uint64_t;
const int K=63;
#endif
using Wide=__uint128_t;
const int P=2147483647;
const int N=82;
const int MAXL=40;
Mask bit(int m){return Mask(1)<<(m-1);}
int high(Mask z){
    assert(z);
#ifdef ALL_SIZES
    if(z>>64)return 128-__builtin_clzll(z>>64);
#endif
    return 64-__builtin_clzll(z);
}
Wide at(int i){return Wide(1)<<i;}
int countbits(Wide b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
int first(Wide b){return uint64_t(b)?__builtin_ctzll(b):64+__builtin_ctzll(b>>64);}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}

struct Arc{
    int x,y,base,s,r;
    unsigned char q[K+1];
#ifdef BANDS
    unsigned char upper[K+1];
#endif
};
using Line=array<Mask,N>;
struct Edge{
    bool ready=false;
    vector<Line> table;
};
struct Problem{
    int n,L,A,M,rev,supplied,rounding;
    bool mapped=false;
    int maxA;
    double until;
    long long nodes=0, leaves=0, covers=0, open=0;
    bool cap=false;
    Mask full;
    Wide unit,price[K+1];
    vector<Arc> visits;
    vector<int> row[MAXL], bucket[MAXL][N],order;
    Edge edges[MAXL][MAXL];
    Line alone[MAXL], stack[MAXL+1];
    int w[MAXL],target[MAXL],book[N],hint[N];
    long long tried[MAXL+1]={},kept[MAXL+1]={};
    uint64_t digest=0;
    Wide low[MAXL+1];
    vector<pair<Wide,int>> arcs[N];
    bool late(){
        return cap || (cap=(cpu()>=until));
    }
    void read(int nv){
        assert(2<=n && n<=N && 1<=L && L<=MAXL && M<=K && M>=1);
        assert(A>=1 && maxA<=n && A<=maxA && M==n+1-A);
        full=(Mask(1)<<M)-1;
        unit=1;
        for(int i=1;i<=M;i++) unit*=i/gcd(i,int(unit%i));
        for(int i=1;i<=M;i++)price[i]=unit/i;
        for(int i=0;i<=L;i++)low[i]=(n+1)*unit;
        visits.resize(nv);
        for(int i=0;i<nv;i++){
            Arc &v=visits[i];
            cin>>v.x>>v.y>>v.s;
            assert(0<=v.x && v.x<=n && 0<=v.y && v.y<n && 0<v.s && v.s<P);
            v.base=(v.x+v.y)%n;
            int r=v.x%L;
            if(mapped)cin>>r;
            assert(0<=r && r<L);
            v.r=r;
            row[r].push_back(i); bucket[r][v.base].push_back(i);
            for(int m=1;m<=M;m++){
#ifdef BANDS
                long long den=16LL*P;
                long long u=16LL*(rev?P-v.s:v.s);
                long long lo=max(0LL,u-1LL*rounding*P);
                long long hi=min(den,u+1LL*rounding*P);
                v.q[m]=min(lo*m/den,((m-1)*lo+den/2)/den);
                v.upper[m]=min(m-1LL,max(hi*m/den,((m-1)*hi+den/2)/den));
#else
                // q in the reverse route counts OTHER copies outside the arc.
                if(!rev) v.q[m]=(rounding?(m-1LL)*v.s+P/2:1LL*m*v.s)/P;
                else {
                    long long t=P-v.s;
                    v.q[m]=(rounding?(2*t*(m-1)+P)/(2LL*P):t*m/P);
                }
#endif
            }
        }
        if(supplied){
            for(int r=0;r<L;r++)cin>>target[r];
            assert(!target[0]);
            if(supplied==2)for(int b=0;b<n;b++)cin>>hint[b];
        }
        for(int r=0;r<L;r++){
            order.push_back(r);
            for(int b=0;b<n;b++){
                auto &v=bucket[r][b];
                if(rev)sort(v.begin(),v.end(),[&](int i,int j){return visits[i].y>visits[j].y;});
                alone[r][b]=rev?chain(v,full):forward(v);
            }
        }
        // Keep w[0] zero. Visit the more constrained remaining rows first.
        Wide cost[MAXL]={};
        for(int r:order)for(int b=0;b<n;b++)cost[r]+=price[high(alone[r][b])];
        stable_sort(order.begin()+1,order.end(),[&](int i,int j){
            return cost[i]!=cost[j]? cost[i]>cost[j] : row[i].size()>row[j].size();});
        stack[0].fill(full);
    }
    // Pairwise compatibility, with end conditions handled separately.
    Mask pairmask(const Arc& x,const Arc& y,Mask z){
        int d=y.y-x.y;
        for(Mask t=z-1;t;t&=t-1){
            int m=first(t)+1;
#ifdef BANDS
            if(y.q[m] > x.upper[m]+max(0,d) || x.q[m] > y.upper[m]+max(0,-d))z^=bit(m);
#else
            int k=int(y.q[m])-x.q[m];
            if(k<min(0,d) || k>max(0,d))z^=bit(m);
#endif
        }
        return z;
    }
    Mask forward(const vector<int> &ids){
        Mask z=full;
        for(int i:ids){
            const auto &v=visits[i];
            for(Mask t=z-1;t;t&=t-1){
                int m=first(t)+1;
#ifdef BANDS
                if(v.q[m]>v.y || m-1-v.upper[m]>n-1-v.y)z^=bit(m);
#else
                if(v.q[m]>v.y || m-1-v.q[m]>n-1-v.y)z^=bit(m);
#endif
            }
            if(z==1)return z;
            for(int j:ids){
                if(i==j)break;
                z=pairmask(v,visits[j],z);
            }
        }
        return z;
    }
    // Reverse route. Sorted by length n-1-y from the other side of b.
    Mask chain(const vector<int> &ids,Mask initial){
        Mask good=1;
        for(Mask t=initial&~Mask(1);t;t&=t-1){
            int m=1+first(t),left=0,copies=0;
            bool ok=true;
#ifdef BANDS
            int top=0;
            for(int i:ids){
                auto &v=visits[i];
                int right=n-1-v.y;
                copies=max(copies,int(v.q[m]));
                top=min(int(v.upper[m]),top+right-left);
                if(copies>top){ok=false;break;}
                left=right;
            }
            if(ok && copies<=m-1 && top+n-1-left>=m-1)good|=bit(m);
#else
            for(int i:ids){
                auto &v=visits[i];
                int right=n-1-v.y;
                int next=v.q[m];
                if(next<copies || next-copies>right-left){ok=false;break;}
                left=right;copies=next;
            }
            if(ok && copies<=m-1 && m-1-copies<=n-1-left)good|=bit(m);
#endif
        }
        return good;
    }
    // Entries b in row r and c in row h coincide iff w[h]-w[r] = b-c.
    Edge &edge(int r,int h){
        Edge &e=edges[r][h];
        if(e.ready)return e;
        e.table.resize(n);
        vector<int> both;
        for(int b=0;b<n;b++)for(int c=0;c<n;c++){
            Mask z=alone[r][b]&alone[h][c];
            auto &u=bucket[r][b],&v=bucket[h][c];
            if(z!=1 && !u.empty() && !v.empty()){
                if(!rev){
                    for(int i:u)for(int j:v)z=pairmask(visits[i],visits[j],z);
                }else{
                    both.clear();
                    merge(u.begin(),u.end(),v.begin(),v.end(),back_inserter(both),
                        [&](int i,int j){return visits[i].y>visits[j].y;});
                    z=chain(both,z);
                }
            }
            e.table[(n+b-c)%n][b]=z;
        }
        e.ready=true;
        return e;
    }
#ifdef PRIORITY
#include "priority.h"
#endif
    // Exact cover. Root each new group at a remaining site. Arc demands on
    // selected members must be attainable within the still available sites.
    bool grow(Wide unused,Wide picked,Wide more,int need,int m,int k){
        if(((++covers)&2047)==0 && late())return false;
        int available=countbits(more);
        if(available<need)return false;
        for(Wide t=picked;t;t&=t-1)for(auto [arc,i]:arcs[first(t)]){
            int want=visits[i].q[m]-countbits(arc&picked);
            int can=countbits(arc&more);
            if(want<0 || want>need || want>can || need-want>available-can)return false;
        }
        if(!need){
            for(Wide t=picked;t;t&=t-1)book[first(t)]=k;
            return cover(unused^picked,k+1);
        }
        while(more && !cap){
#ifdef PRIORITY
            int j=priority(more);
            Wide u=at(j);more^=u;
            if(grow(unused,picked|u,more&allowed[j][m],need-1,m,k))return true;
#else
            Wide u=more&-more;more^=u;
            if(grow(unused,picked|u,more,need-1,m,k))return true;
#endif
        }
        return false;
    }
    bool cover(Wide unused,int k){
        if(!unused || k==A)return !unused && k==A;
        int left=countbits(unused);
        if(left<A-k)return false;
        int b=first(unused);
        auto &d=stack[L];
#ifdef PRIORITY
        Wide lower=0;
        for(Wide u=unused;u;u&=u-1)lower+=price[high(d[first(u)])];
        if(lower>unit*(A-k))return false;
        int visits=countbits(unused&observed);
        if(visits+(visits!=left)<=A-k){
            int atGroup=k;
            for(Wide u=unused&observed;u;u&=u-1)book[first(u)]=atGroup++;
            int freeIndex=0;
            for(Wide u=unused&~observed;u;u&=u-1)
                book[first(u)]=atGroup+(freeIndex++)%(A-atGroup);
            return true;
        }
        b=priority(unused);
        for(int m=min(M,left-(A-k-1));m>=1 && !cap;m--)if(d[b]&bit(m)){
            Wide more=m==1?0:allowed[b][m]&unused;
            for(Wide u=more;u;u&=u-1)if(!(d[first(u)]&bit(m)))more^=at(first(u));
            if(grow(unused,at(b),more,m-1,m,k))return true;
        }
#else
        for(Wide u=unused;u;u&=u-1)
            if(high(d[first(u)])<high(d[b]))b=first(u);
        for(int m=1;m<=min(M,left-(A-k-1)) && !cap;m++)if(d[b]&bit(m)){
            Wide more=0;
            for(Wide u=unused^at(b);u;u&=u-1){
                int j=first(u);
                if((d[j]&bit(m)) && (supplied!=2 || hint[j]==hint[b]))more|=at(j);
            }
            if(supplied==2 && (countbits(more)!=m-1 || count(hint,hint+n,hint[b])!=m))continue;
            if(grow(unused,at(b),more,m-1,m,k))return true;
        }
#endif
        return false;
    }
#ifdef GROUPS
#include "group_cover.h"
#endif
    bool finish(){
        leaves++;
        if(A!=maxA){open++;return false;} // joint relaxation only, rerun separately
        for(int b=0;b<n;b++)arcs[b].clear();
        for(int i=0;i<int(visits.size());i++){
            auto &v=visits[i];
            int b=(v.base+w[v.r])%n;
            Wide a=0;
            if(rev)for(int k=1;k<n-v.y;k++)a|=at((b+k)%n);
            if(!rev)for(int k=1;k<=v.y;k++)a|=at((b+n-k)%n);
            arcs[b].emplace_back(a,i);
        }
#ifdef PRIORITY
        assert(!supplied);
        if(!tighten())return false;
#endif
#ifdef GROUPS
        if(!supplied)return catalog();
#endif
        return cover(at(n)-1,0);
    }
    bool search(int d){
        if(d==L)return finish();
        int r=order[d];
        const Line *relative[MAXL];
        for(int j=0;j<d;j++)edge(r,order[j]);
        int start=supplied?target[r]:0,end=(supplied || d==0)?start+1:n;
#ifdef PRIORITY
        for(int a:digits(d,r,start,end)){
            if(cap)break;
#else
        for(int a=start;a<end && !cap;a++){
#endif
            if(((++nodes)&4095)==0 && late())return false;
            w[r]=a;
            tried[d]++;
            for(int j=0;j<d;j++){
                int h=order[j];
                relative[j]=&edges[r][h].table[(n+w[h]-a)%n];
            }
            Wide cost=0;
            int p=a;
            for(int b=0;b<n;b++){
                Mask z=stack[d][p]&alone[r][b];
                for(int j=0;j<d && z!=1;j++)z&=(*relative[j])[b];
                stack[d+1][p]=z;
                cost+=price[high(z)];
                if(++p==n)p=0;
            }
            low[d]=min(low[d],cost);
            // Rolling cross-check only. Completeness comes from the full
            // independently recomputed tree and the per-depth branch counts.
            digest=(digest ^ Mask(cost) ^ (Mask(d)<<55) ^ a)*1099511628211ULL;
            if(cost>unit*maxA)continue;
            kept[d]++;
            if(search(d+1))return true;
        }
        return false;
    }
    void run(){
        bool yes=search(0);
#ifdef SPARSE
        if(!yes)cap=true; // restricted search can never prove a negative
#endif
        cout<<(yes?"YES":cap?"CAP":open?"OPEN":"NO")<<" "<<nodes<<" "<<leaves<<" "<<covers<<" "<<digest;
        for(int d=0;d<L;d++)cout<<" "<<order[d]<<" "<<tried[d]<<" "<<kept[d]<<" "<<double(low[d])/double(unit);
        if(yes){
            for(int i=0;i<L;i++)cout<<" "<<w[i];
            for(int i=0;i<n;i++)cout<<" "<<book[i];
        }
    }
};
#ifndef WORD_LIBRARY
int main(){
    ios_base::sync_with_stdio(false); cin.tie(nullptr);
    int nv;
    double budget;
    cout.precision(12);
    while(true){
        Problem p;
        if(!(cin>>p.n>>p.L>>p.A>>p.maxA>>p.rev>>p.supplied>>p.rounding>>nv>>budget))break;
        double start=cpu();
        if(p.L<0){p.L=-p.L;p.mapped=true;}
        p.M=p.n+1-p.A;p.until=start+budget;
        p.read(nv);
        p.run();
        cout<<" "<<cpu()-start<<endl;
    }
}
#endif
