// Arc consistency on visible return intervals for stable extraction.
// No reset slots are variables here.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Mask=__uint128_t;
using Row=array<int,83>;
Mask bit(int i){return Mask(1)<<i;}
int low(Mask x){
    assert(x);
    return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));
}
int high(Mask x){
    assert(x);
    return uint64_t(x>>64)?127-__builtin_clzll(uint64_t(x>>64)):63-__builtin_clzll(uint64_t(x));
}
Mask below(int x){return bit(x)-1;}
Mask above(int x){return ~below(x+1);}
int countbits(Mask x){return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));}

struct Problem{
    int n,m;
    vector<int> wire;
    vector<Row> scatter,gather;
    vector<pair<int,int>> links;
    void read(){
        vector<int> last(n,-1);
        for(int i=0;i<m;++i){
            int c;cin>>c;
            assert(c>=0 && c<n);
            wire.push_back(c);
            if(last[c]!=-1){
                assert(i-last[c]>=2);
                links.emplace_back(last[c],i);
            }
            last[c]=i;
        }
        for(auto p:{&scatter,&gather}){
            p->resize(m);
            for(auto& q:*p){
                for(int j=0;j<n;++j){
                    cin>>q[j];
                    assert(cin && q[j]>=0 && q[j]<n);
                }
                assert(q[0]==0);
            }
        }
        for(int t=0;t<m;++t)for(int j=0;j<n;++j)
            assert(scatter[t][gather[t][j]]==j);
    }
    // A physical forward pass projects reachable slots. A backward pass
    // removes choices that cannot make it to the next read.
    bool forward(vector<Mask>& dom,int u,int t)const{
        vector<Mask> layer(t-u);
        Mask reach=bit(scatter[u+1][1]);
        for(int j=u+2;j<t;++j){
            layer[j-u]=reach;
            int lo=low(dom[j]), hi=high(dom[j]);
            Mask next=0;
            while(reach){
                int x=low(reach);reach&=reach-1;
                if(x>lo)next|=bit(scatter[j][x]);
                if(x<hi)next|=bit(scatter[j][x+1]);
            }
            if(!next)return false;
            reach=next;
        }
        reach&=dom[t];
        if(!reach)return false;
        dom[t]=reach;
        for(int j=t-1;j>=u+2;--j){
            Mask old=0,ranks=0;
            for(Mask options=layer[j-u];options;options&=options-1){
                int x=low(options);
                if((bit(scatter[j][x])&reach) && (dom[j]&below(x))){
                    old|=bit(x);ranks|=below(x);
                }
                if(x<n-1 && (bit(scatter[j][x+1])&reach) && (dom[j]&above(x))){
                    old|=bit(x);ranks|=above(x);
                }
            }
            dom[j]&=ranks;
            assert(old && dom[j]);
            reach=old;
        }
        return true;
    }
    // Independent inverse formulation. A post-shuffle slot y comes from
    // position b=gather[y]. Before extraction that was b if r<b, or
    // b-1 if r>=b. The tracked card cannot have been at zero.
    bool backward(vector<Mask>& dom,int u,int t)const{
        vector<Mask> layers(t-u);
        Mask target=dom[t];
        for(int i=t-1;i>=u+2;--i){
            layers[i-u]=target;
            Mask pre=0;
            for(int y=1;y<n;++y)if(target&bit(y)){
                int b=gather[i][y];
                if(dom[i]&(bit(b)-1))pre|=bit(b);
                if(b>1 && (dom[i]>>b))pre|=bit(b-1);
            }
            target=pre;
        }
        Mask possible=0;
        for(int y=1;y<n;++y)if(gather[u+1][y]==1 && (target&bit(y)))possible|=bit(y);
        if(!possible)return false;
        for(int i=u+2;i<t;++i){
            Mask ok=0,reached=0;
            for(int y=1;y<n;++y)if(layers[i-u]&bit(y)){
                int b=gather[i][y];
                Mask r=0;
                if(possible&bit(b))r|=dom[i]&(bit(b)-1);
                if(possible&bit(b-1))r|=(dom[i]>>b)<<b;
                if(r){reached|=bit(y);ok|=r;}
            }
            dom[i]=ok;
            possible=reached;
            assert(possible && ok);
        }
        dom[t]=possible;
        return true;
    }
    vector<Mask> solve(Mask permitted,bool reverse,int& passes,int& examined)const{
        vector<Mask> dom(m,permitted),previous;
        int nlinks=int(links.size());
        do{
            previous=dom;
            ++passes;
            for(int i=0;i<nlinks;++i){
                auto [u,t]=links[reverse?nlinks-1-i:i];
                ++examined;
                bool ok=reverse?backward(dom,u,t):forward(dom,u,t);
                if(!ok)return {};
            }
        }while(previous!=dom);
        return dom;
    }
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int packets,limit;
    while(cin>>packets>>limit){
        vector<Mask> all;
        int ok=0,passes=0,examined=0;
        string flags;
        for(int j=0;j<packets;++j){
            Problem p;
            cin>>p.n>>p.m;
            assert(p.n>=3 && p.n<=83 && p.m>0);
            p.read();
            Mask allowed=bit(limit+1)-2;
            auto d=p.solve(allowed,false,passes,examined);
            auto b=p.solve(allowed,true,passes,examined);
            assert(b==d);
            flags+=(d.empty()?'0':'1');
            ok+=!d.empty();
            all.insert(all.end(),d.begin(),d.end());
            // Only positive controls have a supplied reader sequence.
            int witness;cin>>witness;
            if(witness)for(int i=0;i<p.m;++i){
                int r;cin>>r;
                assert(r>=1 && r<=limit && !d.empty() && (d[i]&bit(r)));
            }
        }
        int lower=0,singles=0;
        if(ok==packets){
            stable_sort(all.begin(),all.end(),[](Mask x,Mask y){return countbits(x)<countbits(y);});
            Mask used=0;
            for(auto x:all)if(!(x&used)){
                ++lower;
                used|=x;
                singles+=(countbits(x)==1);
            }
        }
        cout<<flags<<" "<<lower<<" "<<singles<<" "<<passes<<" "<<examined<<endl;
    }
}
