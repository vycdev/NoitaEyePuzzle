// Congruence checks on the graph of tied actions. Each active boundary
// has one vertex per card. Each action moves a card to its own vertex
// at the next boundary. Equality is equality of occupied slots.
#include <vector>
#include <numeric>
#include <utility>
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
namespace {
constexpr int N=83;
using U=uint8_t;
using pairlist=vector<pair<int,int>>;
struct Graph {
    int m;
    const int* act;
    const U *before,*read;
    pairlist seeds;
    Graph(int k,const int* a,const U* p,const U* z):m(k),act(a),before(p),read(z){
        for(int i=0;i<m;i++)if(act[i]>=0){
            assert(i+1<m && act[i]<m && read[i]<N);
            if(i!=act[i])seeds.emplace_back(i*N+read[i],act[i]*N+read[act[i]]);
        }
    }
    void push(int u,int v,pairlist& q) const {
        int i=u/N,j=v/N;
        if(act[i]>=0 && act[i]==act[j])q.emplace_back(u+N,v+N);
        if(i && j && act[i-1]>=0 && act[i-1]==act[j-1])q.emplace_back(u-N,v-N);
    }
    // A. Merge disjoint sets, following each newly equated pair both ways.
    int merge() const {
        vector<int> leader(m*N),next(m*N,-1);
        iota(leader.begin(),leader.end(),0);
        auto q=seeds;
        while(!q.empty()){
            auto [u,v]=q.back();q.pop_back();
            int a=leader[u],b=leader[v];
            if(a==b)continue;
            for(int x=a;x>=0;x=next[x])for(int y=b;y>=0;y=next[y]){
                if(x/N==y/N)return 0;
                push(x,y,q);
            }
            int tail=b;
            for(int y=b;y>=0;y=next[y]){leader[y]=a;tail=y;}
            next[tail]=next[a];next[a]=b;
        }
        vector<bool> seen(m*N);
        for(int i=0;i<m;i++)if(read[i]<N)seen[leader[i*N+read[i]]]=true;
        for(int i=0;i<m;i++)if(before[i]<N && seen[leader[i*N+before[i]]])return 1;
        return 2;
    }
    // B. Walk all equality paths, adding a direct connection for every
    // length-two path. Extend along common moves and inverse moves.
    int paths() const {
        vector<int> head(m*N,-1),neighbor,tail;
        auto q=seeds;
        auto add=[&](int x,int y){
            neighbor.push_back(y);tail.push_back(head[x]);head[x]=int(neighbor.size()-1);
        };
        bool safe=true;
        for(int i=0;i<m;i++)if(read[i]<N && before[i]==read[i])safe=false;
        for(size_t h=0;h<q.size();h++){
            auto [x,y]=q[h];
            if(x==y)continue;
            if(x/N==y/N)return 0;
            bool exists=false;
            for(int i=head[x];i>=0;i=tail[i])if(neighbor[i]==y){exists=true;break;}
            if(exists)continue;
            if((x%N==read[x/N] && y%N==before[y/N]) ||
               (y%N==read[y/N] && x%N==before[x/N])) safe=false;
            for(int i=head[x];i>=0;i=tail[i])q.emplace_back(y,neighbor[i]);
            for(int i=head[y];i>=0;i=tail[i])q.emplace_back(x,neighbor[i]);
            add(x,y);add(y,x);
            if(act[x/N]!=-1 && act[x/N]==act[y/N])q.emplace_back(x+N,y+N);
            if(x>=N && y>=N && act[x/N-1]!=-1 && act[x/N-1]==act[y/N-1])
                q.emplace_back(x-N,y-N);
        }
        return safe?2:1;
    }
};
}
extern "C" int audit(int m,const int* actions,const U* before,const U* read){
    Graph g(m,actions,before,read);
    int a=g.merge(),b=g.paths();
    assert(a==b);
    return a;
}
