// W795 route A. Project each clock constraint to every pair of rows.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <deque>
#include <iostream>
#include <numeric>
#include <vector>
#include <string>
using namespace std;
namespace {
constexpr int N=83;
using Bits=unsigned __int128;
Bits unit(int a){return Bits(1)<<a;}
int first(Bits b){return (uint64_t)b ? __builtin_ctzll(b) : 64+__builtin_ctzll(b>>64);}
int sizeOf(Bits b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
using State=array<Bits,N>;
struct Bin {int lo,hi;};
struct Edge {int other; State support;};
struct Timeout{};
struct Solver {
    int n,T,k; char mode;
    vector<int> book;
    vector<vector<vector<int>>> visits;
    vector<vector<Edge>> links;
    clock_t start;
    double limit;
    int bad=-1, cause=-1, tick=-1, minimum=1000, depth=0;
    long long cuts=0, splits=0, nodes=0;
    State chosen{};
    double cpu() const {return double(clock()-start)/CLOCKS_PER_SEC;}
    void budget() const {if(cpu()>limit) throw Timeout{};}
    bool search(State state,int level,int last=-1){
        if((++nodes&255)==0) budget();
        depth=max(depth,level);
        deque<int> q;
        bool pending[N]={};
        for(int g=0;g<k;g++)if(last<0 || g==last){q.push_back(g); pending[g]=true;}
        while(!q.empty()){
            int g=q.front(); q.pop_front(); pending[g]=false;
            for(const auto& e:links[g]){
                int h=e.other;
                Bits ok=0,b=state[g],old=state[h];
                for(;b;b&=b-1){
                    ok|=e.support[first(b)];
                    if((ok&old)==old)break;
                }
                if((old&ok)==old)continue;
                state[h]&=ok;
                cuts+=sizeOf(old)-sizeOf(state[h]);
                if(!state[h]){
                    if(bad<0){bad=h;cause=g;}
                    return false;
                }
                if(!pending[h]){pending[h]=true;q.push_back(h);}
            }
        }
        int row=-1, m=n+1;
        for(int g=0;g<k;g++){
            int u=sizeOf(state[g]);
            if(u>1 && (u<m || (u==m && links[g].size()>links[row].size()))){row=g;m=u;}
        }
        if(row==-1){chosen=state;return true;}
        for(Bits b=state[row];b;b&=b-1){
            ++splits;
            state[row]=b&-b;
            if(search(state,level+1,row))return true;
        }
        return false;
    }
    string run(){
        // Positive cyclic distances back from a fixed endpoint to earlier copies.
        int scale=1;
        vector<vector<int>> delta(n);
        for(int b=0;b<n;b++){
            for(int j=0;j<n;j++)if(book[b]==book[j] && j!=b)delta[b].push_back((n+b-j)%n);
            sort(delta[b].begin(),delta[b].end());
            int m=int(delta[b].size())+1;
            if(m>1)scale=lcm(scale, mode=='R'?2*m-2:m);
        }
        vector<vector<Bin>> byrank(n,vector<Bin>(n));
        for(int y=0;y<n;y++)for(int a=0;a<n;a++){
            auto& d=delta[(a+y)%n];
            int m=int(d.size())+1, o=upper_bound(d.begin(),d.end(),y)-d.begin();
            Bin z={0,scale};
            if(mode=='F')z={scale/m*o,scale/m*(o+1)};
            else if(m>1)z={max(0,scale/(2*m-2)*(2*o-1)),min(scale,scale/(2*m-2)*(2*o+1))};
            byrank[y][a]=z;
        }
        State state{};
        vector<vector<vector<Bin>>> bins(k,vector<vector<Bin>>(T));
        for(int g=0;g<k;g++){
            state[g]=unit(n)-1;
            for(int t=0;t<T;t++)if(!visits[g][t].empty()){
                auto& v=bins[g][t]; v.assign(n,{0,scale});
                for(int y:visits[g][t])for(int a=0;a<n;a++){
                    Bin z=byrank[y][a];
                    v[a].lo=max(v[a].lo,z.lo);
                    v[a].hi=min(v[a].hi,z.hi);
                    if(v[a].lo>=v[a].hi)state[g]&=~unit(a);
                }
                if(!state[g]){bad=g;tick=t;minimum=0;return "row";}
            }
            minimum=min(minimum,sizeOf(state[g]));
        }
        links.resize(k);
        // Accumulate masks by a threshold sweep for each incident row and clock.
        vector<vector<State>> compatible(k,vector<State>(k));
        vector<vector<bool>> seen(k,vector<bool>(k));
        for(int t=0;t<T;t++){
            vector<int> rows;
            for(int g=0;g<k;g++)if(!bins[g][t].empty())rows.push_back(g);
            for(int g:rows){
                vector<int> ord(n); iota(ord.begin(),ord.end(),0);
                auto& v=bins[g][t];
                sort(ord.begin(),ord.end(),[&](int a,int b){return v[a].lo<v[b].lo;});
                vector<int> end=ord;
                sort(end.begin(),end.end(),[&](int a,int b){return v[a].hi<v[b].hi;});
                for(int h:rows)if(h>g){
                    State& sup=compatible[g][h];
                    if(!seen[g][h]){sup.fill(state[g]);seen[g][h]=true;}
                    bool any=false;
                    auto& w=bins[h][t];
                    // Binary search on the small set of possible endpoints via cumulative masks.
                    State left{},right{};
                    Bits b=0;
                    for(int i=0;i<n;i++){b|=unit(ord[i]);left[i]=b;}
                    b=0;
                    for(int i=n-1;i>=0;i--){b|=unit(end[i]);right[i]=b;}
                    for(Bits r=state[h];r;r&=r-1){
                        int a=first(r);
                        if(!sup[a])continue;
                        int i=lower_bound(ord.begin(),ord.end(),w[a].hi,[&](int j,int x){return v[j].lo<x;})-ord.begin();
                        int j=upper_bound(end.begin(),end.end(),w[a].lo,[&](int x,int l){return x<v[l].hi;})-end.begin();
                        sup[a]&=(i && j<n)?left[i-1]&right[j]:0;
                        any|=sup[a]!=0;
                    }
                    if(!any){bad=g;cause=h;tick=t;return "pair";}
                }
            }
        }
        for(int g=0;g<k;g++)for(int h=g+1;h<k;h++)if(seen[g][h]){
            const State& sup=compatible[g][h];
            State back{}; bool full=true;
            for(Bits r=state[h];r;r&=r-1){
                int a=first(r);
                full&=sup[a]==state[g];
                for(Bits b=sup[a];b;b&=b-1)back[first(b)]|=unit(a);
            }
            if(!full){links[g].push_back({h,back});links[h].push_back({g,sup});}
        }
        budget();
        if(search(state,0))return "yes";
        return splits ? "branch" : "prop";
    }
};
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(true){
        Solver s; int count;
        if(!(cin>>s.n>>s.k>>s.T>>count>>s.mode>>s.limit))break;
        s.start=clock();
        s.book.resize(s.n);
        for(int& x:s.book)cin>>x;
        s.visits.assign(s.k,vector<vector<int>>(s.T));
        while(count--){int g,y,t;cin>>g>>y>>t;s.visits[g][t].push_back(y);}
        string status;
        try{status=s.run();}catch(Timeout&){status="cap";}
        cout<<status<<' '<<s.bad<<' '<<s.cause<<' '<<s.tick<<' '<<s.minimum<<' '<<s.cuts<<' '<<s.splits<<' '<<s.nodes<<' '<<s.depth<<' '<<s.cpu();
        if(status=="yes")for(int i=0;i<s.k;i++)cout<<' '<<first(s.chosen[i]);
        cout<<endl;
    }
}
