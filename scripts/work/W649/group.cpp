// Anonymous support costs only. All alphabets use the same physical rank order.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <set>
#include <utility>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
constexpr int N=83, INF=2000;
using Row=array<int,N>;
using Grid=array<Row,N>;
using Edge=pair<int,int>;
struct Phase {
    vector<Edge> cells;
    vector<Bits> levels;
    void prepare(int d){
        levels.clear();
        Row hist{};
        for(auto [q,y]:cells){
            int x=(y+q*(N-d))%N;
            int k=hist[x]++;
            if((int)levels.size()<=k) levels.push_back(0);
            levels[k]|=Bits(1)<<x;
        }
    }
    int errors(Bits image) const {
        int count=0;
        for(auto layer:levels)
            count+=__builtin_popcountll(layer&image)+__builtin_popcountll((layer&image)>>64);
        return (int)cells.size()-count;
    }
};

int readint(){
    int n;
    assert(scanf("%d",&n)==1);
    return n;
}
struct Palette {
    vector<Bits> group,sw;
    vector<vector<int>> idx;
    vector<Edge> edge;
    set<Bits> current;
    void setup(const vector<Row>& maps,const vector<Edge>& wiring){
        set<int> switches;
        for(auto [a,f]:wiring) switches.insert(f);
        set<Bits> all,small;
        set<int> allowed;
        int n=readint();
        while(n--) allowed.insert(readint());
        for(int i=0;i<(int)maps.size();i++){
            Row inv{};
            for(int x=0;x<N;x++) inv[maps[i][x]]=x;
            for(int b=0;b<N;b++){
                Bits mask=0,pre=0;
                for(int x:allowed) mask|=Bits(1)<<((maps[i][x]+b)%N);
                for(int y=0;y<N;y++)
                    if(allowed.count(inv[(y+N-b)%N])) pre|=Bits(1)<<y;
                assert(mask==pre);
                all.insert(mask);
                if(switches.count(i)) small.insert(mask);
            }
        }
        group.assign(all.begin(),all.end());
        sw.assign(small.begin(),small.end());
        idx.resize(maps.size());
        for(int i:switches){
            for(int b=0;b<N;b++){
                Bits mask=0;
                for(int x:allowed) mask|=Bits(1)<<((maps[i][x]+b)%N);
                auto it=lower_bound(sw.begin(),sw.end(),mask);
                assert(it!=sw.end() && *it==mask);
                idx[i].push_back(it-sw.begin());
            }
        }
        set<pair<int,vector<int>>> unique;
        for(auto [a,i]:wiring){
            if(unique.emplace(a,idx[i]).second) edge.emplace_back(a,i);
            current.insert(sw[idx[i][a]]);
        }
    }
    array<int,6> solve(vector<Phase> &data,bool check){
        int direct=0,exact=INF,common=INF,wide=INF;
        Row smin,gmin;
        smin.fill(INF);
        gmin.fill(INF);
        vector<int> cost(sw.size());
        // Short two-phase packets also checked by literal nested enumeration.
        int brute=INF;
        for(int d=0;d<N;d++){
            int s=0,g=0,r=0;
            Row dp;
            dp.fill(INF);
            dp[0]=0;
            vector<vector<int>> copy;
            for(auto &phase:data){
                phase.prepare(d);
                if(!d){
                    int best=INF;
                    for(auto m:current) best=min(best,phase.errors(m));
                    direct+=best;
                }
                int a=INF,b=INF;
                for(size_t i=0;i<sw.size();i++){
                    cost[i]=phase.errors(sw[i]);
                    a=min(a,cost[i]);
                }
                b=a;
                if(b) for(auto m:group){
                    b=min(b,phase.errors(m));
                    if(!b) break;
                }
                if(check) copy.push_back(cost);
                s+=a;
                g+=b;
                smin[r]=min(smin[r],a);
                gmin[r]=min(gmin[r],b);
                Row next;
                next.fill(INF);
                for(auto [add,i]:edge){
                    auto &ids=idx[i];
                    for(int j=0;j<N;j++){
                        int prev=j-add+(j<add?N:0);
                        next[j]=min(next[j],dp[prev]+cost[ids[j]]);
                    }
                }
                dp=next;
                r++;
            }
            if(check){
                for(auto [a,i]:edge) for(auto [b,j]:edge) if((a+b)%N==d)
                    brute=min(brute,copy[0][idx[i][a]]+copy[1][idx[j][d]]);
            }
            exact=min(exact,dp[d]);
            common=min(common,s);
            wide=min(wide,g);
        }
        if(check) assert(exact==brute);
        int fs=0,fg=0;
        for(int i=0;i<(int)data.size();i++) fs+=smin[i],fg+=gmin[i];
        assert(direct>=common && exact>=common && common>=fs && common>=wide && wide>=fg && fs>=fg);
        return {direct,exact,common,fs,wide,fg};
    }
};

int main(){
    vector<Row> maps(readint());
    for(auto &r:maps) for(int &x:r) x=readint();
    vector<Edge> wiring(readint());
    for(auto &e:wiring){
        e.first=readint();
        e.second=readint();
    }
    Palette pal[4];
    for(auto &p:pal){
        p.setup(maps,wiring);
        printf("%zu %zu %zu %zu\n",p.current.size(),p.edge.size(),p.sw.size(),p.group.size());
    }
    int count=readint();
    while(count--){
        int num=readint();
        vector<Phase> data(num);
        for(auto &p:data){
            int n=readint();
            while(n--){
                int q=readint(),y=readint();
                p.cells.emplace_back(q,y);
            }
        }
        int np=readint();
        for(int i=0;i<np;i++)
            for(int x:pal[i].solve(data,num==2)) printf("%d ",x);
        puts("");
    }
}
