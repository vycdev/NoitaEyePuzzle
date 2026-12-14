// Second segment traversal. For each candidate START compute its chronological
// first-completion map with independent frequency queues. Search across starts.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <ctime>
#include <cstdint>
using L=int64_t;
struct Map {
    // At a given start the 83rd,82nd,81st new labels arrived at p[0:3].
    int pos[3]{},last[2]{};
    int get(int h,int f)const {
        return pos[f+int(h==last[0] || (f && h==last[1]))];
    }
};
constexpr L P=2147483647;
struct Window {
    int need,count[83]{},left=0;
    explicit Window(int k):need(k){}
    inline int take(int i,const std::vector<int>& seq){
        need-=count[seq[i]]++==0;
        if(need>0) return -1;
        while(need<0 || count[seq[left]]>1) need+=!--count[seq[left++]];
        assert(i-left<4096);
        return left;
    }
};
struct Scan {
    int n;
    std::vector<L> stream;
    std::vector<Map> tab;
    std::vector<int> seq;
    std::vector<std::array<int,8>> reach;
    explicit Scan(int n):n(n),stream(n),tab(n+1),seq(n),reach(n+1) {
        L x=234899046;
        for(int i=0;i<n;++i){
            stream[i]=x;
            // Modular division, independent of the inverse-multiply path.
            L v=(-x*5790)%16807;
            if(v<0) v+=16807;
            assert((x+P*v)%16807==0);
            x=(x+P*v)/16807;
        }
    }
    void build(L u,L v){
        Window a(83),b(82),c(81);
        tab[0].pos[0]=tab[0].pos[1]=tab[0].pos[2]=-1;
        bool seen[83]{};
        int count=0;
        for(int i=0;i<n;++i){
            __int128 z=(__int128(82)*v+u)*2*stream[i]+__int128(v-u)*P;
            seq[i]=int(z/(2*__int128(v)*P));
            int x=a.take(i,seq),y=b.take(i,seq),z1=c.take(i,seq);
            if(!seen[seq[i]]) {seen[seq[i]]=true; ++count;}
            // Before the 83rd first arrival, an absent label may be
            // exactly the prescribed hold. Keep both absent names at 81.
            int f0=x<0?-1:seq[x],f1=y<0?-1:seq[y];
            if(count>=81 && count<83) {
                for(int l=0;l<83;l++) if(!seen[l]) {
                    if(f0<0) f0=l; else f1=l;
                }
            }
            tab[i+1]={{x,y,z1},{f0,f1}};
        }
    }
    int finish(int start,int pol,int k,int f) const {
        for(int j=0;j<k && start>=0;++j) {
            int hold=pol==1?0:pol==2?82:pol==3?j:82-j;
            start=tab[start].get(hold,f);
        }
        return start;
    }
    int lower(int target,int h,int k,int f)const{
        int u=0,v=n;
        assert(finish(v,h,k,f)>=target); // all earlier physical starts end too early
        while(v-u>1){
            int mid=(u+v)/2;
            if(finish(mid,h,k,f)<target) u=mid; else v=mid;
        }
        return v;
    }
    void solve(int tick){
        constexpr int gaps[]={26,27,29,30,36,37,81,82};
        int peak[8]{};
        // With an arbitrary hold, the last-needed raw arrival is 81 or 82.
        // For each starting offset track the longest trajectory ending at g.
        for(int d=0;d<=n;d++){
            int u=tab[d].pos[1],v=tab[d].pos[2];
            for(int j=0;j<8;j++){
                int length=-1;
                if(d==gaps[j]) length=0;
                else if(v>=gaps[j]){
                    if(u>=0 && reach[u][j]>=0) length=reach[u][j]+1;
                    if(reach[v][j]>=0) length=std::max(length,reach[v][j]+1);
                }
#ifdef MIXED
                int w=tab[d].pos[0];
                if(w>=gaps[j] && reach[w][j]>=0) length=std::max(length,reach[w][j]+1);
#endif
                reach[d][j]=length;
                peak[j]=std::max(peak[j],length);
            }
        }
        int index=0;
        for(int a:{27,30,37}) for(int k:{a,a+1}){
            for(int h=1;h<=4;h++) for(int f:{0,1}) for(int m:{a,82}) for(int s:{0,1}) {
                int g=m-1+s;
                int u=lower(g,h,k,f);
                if(finish(u,h,k,f)==g){
                    int v=lower(g+1,h,k,f);
                    int id=((index*5+h)*2+f)*4+(m==82?2:0)+s;
                    printf("w %d %d %d %d\n",id,tick,u,v);
                }
            }
            for(int kind=0;kind<4;kind++){
                int j=kind<2 ? (index/2)*2+kind : 6+kind-2;
                if(peak[j]>=k) printf("free %d %d\n",240+index*4+kind,tick);
            }
            ++index;
        }
        for(int j=0;j<8;j++) {
            // Even the earliest possible completion map from n stays above
            // all g for 38 steps, excluding paths from untested starts.
            int d=n;
            for(int k=0;k<38;k++){d=tab[d].pos[0];assert(d>gaps[j]);}
        }
    }
};
#ifndef W750_EMBED
int main(int argc,char** argv){
    assert(argc==2);
    clock_t start=clock();
    Scan s(atoi(argv[1]));
    long long u,v;
    int tick=0;
    while(scanf("%lld%lld",&u,&v)==2){
        assert(clock()-start<1500.0*CLOCKS_PER_SEC);
        s.build(u,v);
        s.solve(tick++);
    }
    printf("stats %d %.5f\n",tick,double(clock()-start)/CLOCKS_PER_SEC);
}
#endif
