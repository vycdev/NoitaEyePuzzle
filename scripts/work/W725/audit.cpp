// Second capacity check. Input tables from jump-ahead inverse permutations.
// Directly accumulate checksum residues by addition; keep the intersection
// of necessary ranks as well as both permitted bit supports.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <vector>
#include <algorithm>
#include <random>
using namespace std;
using Word=unsigned __int128;
using Count=uint64_t;
struct Summary {
    Word known, low, high;
};
struct Level {
    vector<int> queue;
    vector<Summary> slot;
    vector<unsigned char> live;
    void init(int size) {
        queue.reserve(size);
        slot.resize(size);
        live.resize(size);
    }
    void reset() {
        for(int i:queue)live[i]=0;
        queue.clear();
    }
    void put(int id,Summary x,Count &collisions) {
        auto &s=slot[id];
        if(live[id]) {
            ++collisions;
            s.known&=x.known;
            s.low|=x.low;
            s.high|=x.high;
        }else{
            live[id]=1;
            queue.push_back(id);
            s=x;
        }
    }
};

struct Audit {
    int m,n,total,prefix,ignored,budget,nh;
    int costs[2][82], rank[82][32]{};
    vector<int> slots;
    Level levels[2];
    Count nodes=0,questions=0,checks=0,writes=0,collisions=0,maybe=0,shorts=0,rounds[3]{};
    int latest=0;
    bool test(int k,int h,Word fixed,Word labels,int bits) {
        const int mod=1<<bits;
        int maxcost=total-prefix;
        Level *cur=levels,*out=levels+1;
        cur->put(h,Summary{fixed,fixed^labels,labels},collisions);
        while(k<int(slots.size()) && !cur->queue.empty()) {
            int *ranks=rank[slots[k++]];
            checks+=cur->queue.size();
            for(int id:cur->queue) {
                int history=id&(nh-1);
                int tag=id>>m;
                int cost=tag>>bits;
                int checksum=tag&(mod-1);
                int r=ranks[history+nh];
                Word x=Word(1)<<r;
                Summary old=cur->slot[id];
                int dst=(history*2)&(nh-1);
                bool add=cost<maxcost && !(old.known&x);
                for(int b:{1,0}) {
                    bool used=(b?old.high:old.low)&x;
                    if(!used&&!add)continue;
                    Summary next{old.known|x,b?(old.low&~x):(old.low|x),b?(old.high|x):(old.high&~x)};
                    if(used){
                        out->put(tag*nh+dst+b,next,collisions);
                        ++writes;
                    }
                    if(add){
                        int idx=((cost+1)*mod+((checksum+costs[b][r])&(mod-1)))*nh;
                        out->put(idx+dst+b,next,collisions);
                        ++writes;
                    }
                }
            }
            cur->reset();
            swap(cur,out);
        }
        latest=max(latest,k);
        bool alive=!cur->queue.empty();
        cur->reset();
        return alive;
    }
    int solve(int k,int h,Word fixed,Word high,int count) {
        if(++nodes>Count(budget)){--nodes;return -1;}
        if(count==prefix) {
            ++questions;
            int round=0;
            for(int bits:{7,9,10}) {
                ++rounds[round++];
                if(!test(k,h-nh,fixed,high,bits))return 0;
            }
            ++maybe;
            return 1;
        }
        while(k<int(slots.size())){
            int r=rank[slots[k++]][h];
            Word mark=Word(1)<<r;
            h*=2;
            if(h>=2*nh)h=nh+(h%nh);
            if(fixed&mark) {
                if(mark&high)++h;
                continue;
            }
            int a=solve(k,h+1,fixed|mark,high|mark,count+1);
            if(a<0)return a;
            int b=solve(k,h,fixed|mark,high,count+1);
            return b<0?b:(a||b);
        }
        ++shorts;
        return 1;
    }
    void run() {
        nh=1<<m;
        for(int h=1;h<nh*2;++h)for(int r=0;r<n;++r)cin>>rank[r][h];
        int len;cin>>len;slots.resize(len);
        for(int &s:slots)cin>>s;
        assert(cin && prefix>=m);
        mt19937 gen(725);
        for(auto &a:costs)for(int &v:a)v=gen()%1024;
        for(auto &l:levels)l.init((total-prefix+1)*1024*nh);
        int result=solve(0,1,0,0,0);
        cout<<result<<' '<<nodes<<' '<<questions<<' '<<checks<<' '<<writes<<' '<<collisions
            <<' '<<maybe<<' '<<shorts<<' '<<latest;
        for(auto v:rounds)cout<<' '<<v;
        cout<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Audit a;
        if(!(cin>>a.m>>a.n>>a.total>>a.prefix>>a.ignored>>a.budget))break;
        a.run();
    }
}
