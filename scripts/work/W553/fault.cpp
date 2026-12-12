// At most two arbitrary transition overrides in a two-state first-visit rule.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <vector>
#include <map>
#include <chrono>
using namespace std;
using Mask=__uint128_t;
Mask bit(int j){return Mask(1)<<j;}
int pc(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Stamp{
    uint64_t a=0,b=0,c=0;
    void set(int t){
        if(t<64)a|=1ull<<t;
        else if(t<128)b|=1ull<<(t-64);
        else c|=1ull<<(t-128);
    }
    bool get(int t)const{
        if(t<64)return a>>t&1;
        if(t<128)return b>>(t-64)&1;
        return c>>(t-128)&1;
    }
    int intersect(Stamp x)const{
        return __builtin_popcountll(x.a&a)+__builtin_popcountll(x.b&b)+__builtin_popcountll(x.c&c);
    }
};
int n,k,rev,limit,row[192],prior[192],table[4],best[3]={84,84,84};
long long total[3]={};
vector<Mask> sets[3];
void record(int faults,Mask mask){
    ++total[faults];
    int size=pc(mask);
    best[faults]=min(best[faults],size);
    if(size<=limit)sets[faults].push_back(mask);
}
struct Event{Stamp intervening;int anchor,distinct;};
vector<Event> returns;
// Primary: branch on XOR with the prescribed outgoing pair. Prefixes are shared.
void dfs(int t,int state,int used,Stamp back){
    for(;t<n;++t){
        int v=table[2*state+(prior[t]>=0)];
        if(used<k)for(int e=1;e<=3;++e){
            Stamp child=back;
            if((v^e)&2)child.set(t);
            dfs(t+1,(v^e)&1,used+1,child);
        }
        if(v&2)back.set(t);
        state=v&1;
    }
    Mask mask=0;
    for(auto &e:returns){
        int d=e.intervening.intersect(back);
        mask|=bit(back.get(e.anchor)?82-d:e.distinct-d);
    }
    record(used,mask);
}
// Replay: choose override times first. Enumerate alternative actions in
// cyclic order and maintain the seen labels as two MRU lists.
void replay(int a,int b,int x,int y){
    int state=1;
    unsigned char pile[2][83],end[256];
    int size[2]={};
    Mask mask=0;
    for(int t=0;t<n;++t){
        int g=row[t];
        bool seen=prior[t]!=-1;
        int v=(table[2*state+seen]+(t==a?x:0)+(t==b?y:0))%4;
        if(seen){
            int s=end[g],j=size[s]-1;
            while(pile[s][j]!=g)--j;
            int d=size[s]-1-j;
            mask|=bit(s?82-d:d);
            --size[s];
            for(int i=j;i<size[s];++i)pile[s][i]=pile[s][i+1];
        }
        int side=v>=2;
        end[g]=side;
        pile[side][size[side]++]=g;
        state=v%2;
    }
    record((a>=0)+(b>=0),mask);
}
int main(int argc,char**argv){
    assert(argc==5);
    k=atoi(argv[1]);rev=atoi(argv[2]);limit=atoi(argv[3]);
    assert(k>=0&&k<=2);
    cin>>n;assert(n<=192&&n>0);
    map<int,int> last;
    for(int t=0;t<n;++t){
        cin>>row[t];int g=row[t];assert(0<=g&&g<256);
        prior[t]=-1;
        if(!rev){
            if(last.count(g)){
                prior[t]=last[g];
                Event e{{},prior[t],0};
                for(auto p:last)if(p.second>prior[t]){
                    e.intervening.set(p.second);++e.distinct;
                }
                returns.push_back(e);
            }
            last[g]=t;
        }else for(int j=t-1;j>=0;--j)if(row[j]==g){prior[t]=j;break;}
    }
    auto start=chrono::steady_clock::now();
    for(int c=0;c<256;++c){
        for(int j=0;j<4;++j)table[j]=c>>(2*j)&3;
        if(!rev)dfs(0,0,0,{});
        else{
            replay(-1,-1,0,0);
            if(k>=1)for(int a=0;a<n;++a)for(int x=1;x<=3;++x){
                replay(a,-1,x,0);
                if(k>=2)for(int b=a+1;b<n;++b)for(int y=1;y<=3;++y)replay(a,b,x,y);
            }
        }
    }
    vector<Mask> all;
    for(int i=0;i<=k;++i){
        all.insert(all.end(),sets[i].begin(),sets[i].end());
        sort(all.begin(),all.end());
        all.erase(unique(all.begin(),all.end()),all.end());
        auto path=string(argv[4])+to_string(i)+".bin";
        FILE*f=fopen(path.c_str(),"wb");assert(f);
        assert(fwrite(all.data(),sizeof(Mask),all.size(),f)==all.size());fclose(f);
        cout<<total[i]<<" "<<best[i]<<" "<<sets[i].size()<<" "<<all.size()<<"\n";
    }
    cout<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
