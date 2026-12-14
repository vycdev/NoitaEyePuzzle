// Simultaneous frontiers with explicit slope-pair splitting.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
using Z=unsigned __int128;
using u8=uint8_t;
static int pop(Z z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}
static Z bit(int v){return Z(1)<<v;}

struct Edge {Z mask;int end;};
struct Bundle {
    int stamp=0,count;
    Edge always[16],optional[82];
};
struct Multi{
    int n,m,h,nk,fixed,s,d1,d2,cap,budget,nodes;
    const u8 *length,*y,*maps,*key,*index;
    int pos[9]={};
    vector<Bundle> cache;
    vector<u8> inv;
    template<bool rev> Bundle &edges(int p,int b){
        Bundle& set=cache[p*h+b];
        if(set.stamp==s+1) return set;
        set.stamp=s+1;set.count=0;
        for(int i=0;i<nk;i++){
            int t=b,k=(index[i]*h+b)*m;
            Z mask=0;
            const auto digits=key+i*h;
            if(rev){
                for(;t<length[p];t++){
                    int v=y[p*h+t],shift=digits[t-b];
                    if(maps[k+(s+shift)%m]==v){t++;break;}
                    mask|=bit((m+int(inv[k+v])-shift)%m);
                }
            }else{
                while(t<length[p]){
                    int z=int(maps[k+y[p*h+t]])-digits[t-b];
                    ++t;
                    if(z<0) z+=m;
                    if(z==s) break;
                    mask|=bit(z);
                }
            }
            if(i>=fixed) set.optional[i-fixed]={mask,t};
            else if(pop(mask)<cap){
                bool keep=true;
                for(int q=0;q<set.count;q++){
                    Edge e=set.always[q];
                    if(e.end==t && !(e.mask&~mask)){keep=false;break;}
                }
                if(keep) set.always[set.count++]={mask,t};
            }
        }
        return set;
    }

    template<bool rev> int dfs(Z used,int active){
        if(!active) return 1;
        if(nodes>=budget) return -1;
        ++nodes;
        int chosen=-1,width=100,hard=-1;
        Edge moves[18];
        for(int q=0;q<n;q++){
            int p=rev?n-q-1:q;
            if(!(active>>p&1)) continue;
            Bundle& a=edges<rev>(p,pos[p]);
            Edge candidates[18];
            int good=0,best=cap;
            auto add=[&](Edge e){
                Z z=e.mask|used;
                int load=pop(z);
                if(load<cap){
                    best=min(best,load);
                    candidates[good++]={z,e.end};
                }
            };
            for(int i=0;i<a.count;i++) add(a.always[i]);
            if(fixed<nk){
                add(a.optional[d1]);add(a.optional[d2]);
            }
            if(good==0) return 0;
            if(rev?(best>hard || (best==hard && good<width)):
                   (good<width || (good==width && best>hard))){
                chosen=p;hard=best;width=good;
                copy(candidates,candidates+good,moves);
            }
        }
        int prior=pos[chosen];
        for(int q=0;q<width;q++){
            int j=rev?width-q-1:q;
            Edge e=moves[j];
            bool discard=false;
            for(int i=0;i<j;i++)
                if(moves[i].end==e.end && !(moves[i].mask&~e.mask)){discard=true;break;}
            if(discard) continue;
            pos[chosen]=e.end;
            int avail=e.end==length[chosen]?(active^(1<<chosen)):active;
            int ans=dfs<rev>(e.mask,avail);
            pos[chosen]=prior;
            if(ans) return ans;
        }
        return 0;
    }
};

extern "C" int pairs(int method,int m,int h,int n,const u8* length,const u8* y,
                       const u8* tables,int nk,int base,const u8* keys,const u8* index,
                       int capacity,int budget,int* results,double seconds){
    assert(nk-base<=82 && base<=16 && n<=9);
    clock_t start=clock();
    Multi w{};
    w.n=n;w.m=m;w.h=h;w.nk=nk;w.fixed=base;w.cap=capacity;w.budget=budget;
    w.length=length;w.y=y;w.maps=tables;w.key=keys;w.index=index;
    w.cache.resize(n*h);
    if(method){
        int len=h*m*(1+*max_element(index,index+nk));
        w.inv.resize(len);
        for(int j=0;j<len;j+=m)
            for(int i=m-1;i>=0;i--) w.inv[j+tables[j+i]]=i;
    }
    for(int s=0;s<m;++s){
        if(double(clock()-start)/CLOCKS_PER_SEC>=seconds) return 1;
        w.s=s;
        int z=nk==base?2:nk-base;
        for(int i=0;i<z;i++) for(int j=i+1;j<z;j++){
            w.d1=i;w.d2=j;w.nodes=0;
            *results++=method?w.dfs<true>(0,(1<<n)-1):w.dfs<false>(0,(1<<n)-1);
            *results++=w.nodes;
        }
    }
    return 0;
}
