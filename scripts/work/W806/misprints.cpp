// Bound label transcription errors. No completed assignment is sought.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
using namespace std;
using u8 = unsigned char;
using i64 = int64_t;
constexpr int P=2147483647;
struct Event { u8 name, ordinal, slot; };
struct Paths { int count; Event events[3][64]; };

void forecast(int method, int n,const u8 *sizes,int seeded,int every,int retained,
              const u8 *wire,const u8 *text,Paths &paths) {
    // At t=0 a deletion anywhere advances the ordinal by 0 or 1. Deleting
    // the two extremes realizes both possibilities.
    paths.count=(retained && sizes[text[0]]>1)?3:1;
    for(int branch=0;branch<paths.count;++branch) {
        i64 s=seeded;
        int previous=-1, last=-1;
        Event *row=paths.events[branch];
        for(int i=0;i<n;++i) {
            int x=text[i],m=sizes[x],r;
            int blocked = i ? (x==previous ? last : -1) :
                           (branch==1 ? m-1 : branch==2 ? 0 : -1);
            int k=m-(blocked>=0);
            if(!k) { paths.count=0;return; }
            if(method==0) {
                if(every || k>1) s=s*16807%P;
                int q=((k-1)*s+P/2)/P;
                r=q+(blocked>=0 && blocked<=q);
            } else {
                if(every || k!=1) {
                    s=16807*(s%127773)-2836*(s/127773);
                    if(s<0) s+=P;
                }
                int choices[10],len=0;
                for(int v=0;v<m;++v) if(v!=blocked) choices[len++]=v;
                i64 z=(len-1)*s;
                r=choices[z/P+(2*(z%P)>P)];
            }
            row[i]={u8(x),u8(r),wire[i]};
            last=r; previous=x;
        }
    }
}

int chain(int N,int A,const u8 *sizes,int n,const Event *events) {
    int ids[30][128], used[30]={};
    for(int j=0;j<n;j++) {
        const auto &e=events[j];
        int x=e.name;
        if(e.slot>=e.ordinal && e.slot-e.ordinal<=N-sizes[x])
            ids[x][used[x]++]=128*e.ordinal+e.slot;
    }
    int total=0;
    for(int x=0;x<A;x++) {
        if(used[x]<=1) { total+=used[x]; continue; }
        auto p=ids[x];
        sort(p,p+used[x]);
        int gap[128],rank[128],best[128],u=0,score=0;
        for(int j=0;j<used[x];) {
            int start=j++;
            while(j<used[x] && p[j]==p[start]) j++;
            rank[u]=p[start]/128;
            gap[u]=(p[start]%128)-rank[u];
            int b=0;
            for(int i=0;i<u;i++)
                if(rank[i]<rank[u] && gap[i]<=gap[u]) b=max(b,best[i]);
            best[u]=b+(j-start);
            score=max(score,best[u]);
            u++;
        }
        total+=score;
    }
    return total;
}

int sweep(int N,int A,const u8 *sizes,int n,const Event *events) {
    // DP: take or skip physical slot v as the next member. dp[j] stores
    // the best score through the current prefix using exactly j members.
    u8 weight[83][83]={},base[30],used[30]={};
    int a=0;
    for(int x=0;x<A;x++) { base[x]=a; a+=sizes[x]; }
    for(int i=0;i<n;i++) {
        auto e=events[i];
        weight[base[e.name]+e.ordinal][e.slot]++;
        used[e.name]++;
    }
    int sum=0;
    for(int x=0;x<A;x++) if(used[x]) {
        int m=sizes[x];
        if(m==1) {
            auto h=weight[base[x]];
            sum+=*max_element(h,h+N);
            continue;
        }
        // Sweep with the number taken as the outer loop. Biased slot
        // index d = number skipped before this member (0 .. N-m).
        int dp[83]={};
        for(int j=0;j<m;j++) {
            int left=0;
            auto w=weight[base[x]+j]+j;
            for(int d=0;d<=N-m;d++) {
                left=max(left,dp[d]+w[d]);
                dp[d]=left;
            }
        }
        sum+=dp[N-m];
    }
    return sum;
}
extern "C" int batch(int method,int N,int A,const u8 *sizes,int n,int both,
                     int seed,int every,int retained,const u8 *wire,
                     int records,const u8 *texts,u8 *out,double budget) {
    assert(N<=83 && A<=30 && n<=64);
    auto start=clock();
    for(int i=0;i<records;i++) {
        if(i%1024==0 && (clock()-start)/double(CLOCKS_PER_SEC)>budget) return 0;
        auto t=texts+i*n*(both+1);
        Paths l,r;
        forecast(method,n,sizes,seed,every,retained,wire,t,l);
        if(both) forecast(method,n,sizes,seed,every,retained,wire+n,t+n,r);
        else r.count=1;
        int minimum=255;
        for(int j=0;j<l.count;j++) {
            Event all[128];
            copy_n(l.events[j],n,all);
            for(int k=0;k<r.count;k++) {
                if(both) copy_n(r.events[k],n,all+n);
                int len=n*(both+1);
                int ok=method?sweep(N,A,sizes,len,all):chain(N,A,sizes,len,all);
                minimum=min(minimum,len-ok);
            }
        }
        out[i]=minimum;
    }
    return 1;
}
