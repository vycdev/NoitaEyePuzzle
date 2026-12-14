#include "model.hpp"
#include <tuple>
#include <stdexcept>
#include <map>
using namespace std;
namespace{
constexpr int T=136;
struct Event {int t,y,start;};
struct Order {
    Mask pool;
    array<Word,3> used{},low{},high{};
    void add(int t,int d){
        Word b=Word(1)<<(t%64);
        int i=t/64;
        used[i]|=b;
        if(d&1)low[i]|=b;
        if(d&2)high[i]|=b;
    }
    bool fits(const Order &s)const{
        if(pool&s.pool)return false;
        for(int i=0;i<3;i++)
            if(((low[i]^s.low[i])|(high[i]^s.high[i]))&used[i]&s.used[i])return false;
        return true;
    }
};
struct Enum {
    int m,n;
    vector<Event> e;
    vector<int> occ[N];
    vector<array<int,N>> prev;
    vector<pair<int,int>> pairAt[N][N];
    int moves[24][20]={};
    unsigned ok[20][20]={},alt[20][20]={};
    int orders=0,v[4]={};
    unsigned all;
    int serial=0,stamp[T]={},first[T]={};
    vector<Order> cand;
    int branches=0,eligible=0;
    Enum(const Packet&p,int size):m(size),n(p.n){
        vector<int> at[T];
        for(auto&row:p.rows){
            int start=e.size();
            array<int,N> last;
            last.fill(-1);
            for(int t=0;t<int(row.size());t++){
                int y=row[t],i=e.size();
                occ[y].push_back(i);
                for(int j:at[t]){
                    int z=e[j].y;
                    pairAt[min(y,z)][max(y,z)].push_back({i,j});
                }
                at[t].push_back(i);prev.push_back(last);
                last[y]=i;
                e.push_back({t,y,start});
            }
        }
        // h maps candidate rank index to post-step ordinal.
        int h[]={0,1,2,3,0};
        do{
            int id=orders++;
            for(int a=0;a<=m;a++)for(int b=0;b<m;b++)
                moves[id][a*m+b]=(m+h[b]-(a==m?0:h[a]))%m;
            for(int i=0;i<(m+1)*m;i++)for(int j=0;j<(m+1)*m;j++)
                if(moves[id][i]==moves[id][j])ok[i][j]|=1u<<id;
        }while(next_permutation(h,h+m));
        all=(1u<<orders)-1;
        // Independent, enumerate rings in position order, rotate a
        // physical cursor. Index by Lehmer code of the inverse.
        int ring[]={0,1,2,3};
        do{
            int id=0,pos[5]={};
            for(int j=0;j<m;j++)pos[ring[j]]=j;
            for(int a=0;a<m;a++){
                id*=m-a;
                for(int b=a+1;b<m;b++)id+=pos[b]<pos[a];
            }
            int label[20]={};
            for(int x=0;x<=m;x++){
                int j=pos[x];
                for(int step=0;step<m;step++){
                    label[x*m+ring[j]]=step;
                    if(++j==m)j=0;
                }
            }
            for(int j=0;j<m*(m+1);j++)for(int k=0;k<m*(m+1);k++)
                if(label[j]==label[k])alt[j][k]|=1u<<id;
        }while(next_permutation(ring,ring+m));
        for(int j=0;j<20;j++)for(int k=0;k<20;k++)assert(ok[j][k]==alt[j][k]);
    }
    int trans(int i)const{
        int u=m,b=-1,last=-1;
        for(int j=0;j<m;j++){
            if(e[i].y==v[j])b=j;
            int k=prev[i][v[j]];
            if(k>last){last=k;u=j;}
        }
        return u*m+b;
    }
    unsigned independently()const{
        unsigned r=all;
        for(int x=0;x<m;x++)for(int y=x;y<m;y++)
            for(auto [i,j]:pairAt[v[x]][v[y]]){
                r&=alt[trans(i)][trans(j)];
                if(!r)return 0;
            }
        return r;
    }
    // Merge chronological lists. Reset earlier spelling to sentinel m.
    unsigned project(){
        unsigned r=all;
        ++serial;
        int idx[4]={},last=-1,x=m;
        while(r){
            int p=e.size(),b=-1;
            for(int j=0;j<m;j++){
                auto &events=occ[v[j]];
                if(idx[j]<int(events.size())&&events[idx[j]]<p){p=events[idx[j]];b=j;}
            }
            if(b<0)break;
            if(last!=e[p].start){x=m;last=e[p].start;}
            int t=e[p].t,a=x*m+b;
            if(stamp[t]!=serial){stamp[t]=serial;first[t]=a;}
            else r&=ok[first[t]][a];
            idx[b]++;x=b;
        }
        return r;
    }
    unsigned process(){
        unsigned r=project();
        assert(independently()==r);
        if(!r)return 0;
        eligible++;
        Mask pool=0;
        for(int j=0;j<m;j++)pool|=bit(v[j]);
        for(unsigned b=r;b;b&=b-1){
            int id=__builtin_ctz(b);
            Order z{pool};
            for(int t=0;t<T;t++)if(stamp[t]==serial)z.add(t,moves[id][first[t]]);
            // Independently rebuild masks by target and direct predecessor.
            Order w{pool};
            for(int j=0;j<m;j++)for(int i:occ[v[j]])w.add(e[i].t,moves[id][trans(i)]);
            assert(z.used==w.used&&z.low==w.low&&z.high==w.high);
            cand.push_back(z);
        }
        return r;
    }
    void enumerate(int j=0,int lo=0){
        if(++branches>5000000)throw runtime_error("nodes");
        if(j==m){process();return;}
        for(v[j]=lo;v[j]<=n-m+j;v[j]++)enumerate(j+1,v[j]+1);
    }
};
}
#ifndef GRAPH
int main(){
    Packet p;
    int m,lines,queries;
    while(cin>>p.n>>m>>lines>>queries){
        clock_t t=clock();
        p.rows.resize(lines);
        for(auto& row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row)cin>>y;
        }
        Enum a(p,m);
        for(int j=0;j<queries;j++){
            int id;cin>>id;
            for(int i=0;i<m;i++)cin>>a.v[i];
            unsigned good=a.process();assert(good&(1u<<id));
        }
        if(!queries)a.enumerate();
        cout<<a.branches<<" "<<a.serial<<" "<<a.eligible<<" "<<a.cand.size()<<" "<<clock()-t<<endl;
    }
}
#endif
