// Local common-exponent constraints. Both presentations of the same
// permutation are supplied independently; only necessary extra rank sets
// and their residue classes are passed to the in-memory join.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Row=array<uint8_t,83>;
using Mask=__uint128_t;
Row readrow(){
    Row r{},hist{};
    for(int i=0;i<83;++i){
        int x;cin>>x;assert(cin && x>=0 && x<83);
        r[i]=x;
        ++hist[x];
    }
    for(int x:hist)assert(x==1);
    return r;
}
int power(int k,int a,int mod){
    long long v=1;
    for(int i=0;i<a;++i)v=v*k%mod;
    return int(v%mod);
}
struct Event{
    int g,v,n;
    vector<Row> q,s;
    void read(){
        cin>>g>>v>>n;
        Row a=readrow(),b=readrow();
        assert(a[0]==0 && b[0]==0);
        if(!v){q.push_back(a);s.push_back(b);return;}
        q.resize(n);
        s.resize(n);
        iota(q[0].begin(),q[0].end(),0);
        for(int e=1;e<n;++e)for(int j=0;j<83;++j)q[e][j]=q[e-1][a[j]];
        int period=1;
        for(int j=0;j<83;++j){
            int cycle[83],len=0,u=j;
            do{cycle[len++]=u;u=b[u];}while(u!=j);
            period=lcm(period,len);
            for(int e=0;e<n;++e)s[e][j]=cycle[e%len];
        }
        assert(period==n);
        for(int e=0;e<n;++e)for(int j=0;j<83;++j)assert(s[e][q[e][j]]==j);
    }
};
#ifndef W693_EVENT_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int order,count,move,must,limit;
    while(cin>>order>>count>>move>>must>>limit){
        assert(order>=1 && order<=1000000 && count>0 && must<=limit);
        Mask baseline=0;
        for(int j=0;j<must;++j){
            int r;cin>>r;baseline|=Mask(1)<<r;
        }
        Row deck=readrow(),pos=readrow();
        for(int g=0;g<83;++g)assert(deck[pos[g]]==g);
        vector<Event> events(count);
        for(auto& step:events)step.read();
        int last;cin>>last;
        long long checks=0;
        for(int k=0;k<order;++k){
            Row d=deck,p=pos;
            Mask used=baseline,again=baseline;
            int width=must;
            for(int i=0;i<count;++i){
                auto& event=events[i];
                int x=power(k,event.v,event.n);
                // Both decks already have the current repeated label on top.
                assert(d[0]==event.g && p[event.g]==0);
                Row copy=d;
                const auto& q=event.q[x];
                const auto& s=event.s[x];
                for(int j=0;j<83;++j){
                    d[j]=copy[q[j]];
                    p[j]=s[p[j]];
                }
                int g=i+1<count?events[i+1].g:last;
                int r=int(find(d.begin(),d.end(),g)-d.begin());
                assert(r && r<83 && p[g]==r);
                ++checks;
                used|=Mask(1)<<r;
                if(!(again&(Mask(1)<<p[g])))++width;
                again|=Mask(1)<<p[g];
                if(width>limit || i+1==count)break;
                if(move==0)swap(d[0],d[r]);
                else if(move==1)rotate(d.begin(),d.begin()+r,d.begin()+r+1);
                else rotate(d.begin(),d.begin()+r,d.end());
                for(int j=0;j<83;++j){
                    int y=p[j];
                    if(move==0)p[j]=y==r?0:y==0?r:y;
                    else if(move==1)p[j]=y==r?0:y+(y<r);
                    else p[j]=(83+y-r)%83;
                }
            }
            assert(used==again && width==__builtin_popcountll(uint64_t(used))+__builtin_popcountll(uint64_t(used>>64)));
            if(width<=limit){
                Mask extra=used^baseline;
                cout<<k<<" "<<uint64_t(extra)<<" "<<uint64_t(extra>>64)<<"\n";
            }
        }
        cout<<"-1 "<<checks<<" 0"<<endl;
    }
}
#endif
