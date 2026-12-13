// Delay until every entering predecessor gives the same next multiplier.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <ctime>
#include <iostream>
using namespace std;
using Mask=uint64_t;
int unit[40],inv[40][82],idx[82],jump[82][40];
Mask bit(int i){return Mask(1)<<i;}
struct Stats{
    int hist[82]={},arg[2]={},worst=-1;
    void add(int v,int x,int y){
        hist[v]++;
        if(v<81 && v>worst){worst=v;arg[0]=x;arg[1]=y;}
    }
    void dump(){
        cout<<arg[0]<<" "<<arg[1];
        for(auto v:hist)cout<<" "<<v;
        cout<<"\n";
    }
};
int syncset(Mask live,int z,int w){
    for(int t=0;t<=80;t++){
        if((live&(live-1))==0)return t;
        Mask next=0;
        for(Mask m=live;m;m&=m-1)next|=bit(jump[t%2?w:z][__builtin_ctzll(m)]);
        live=next;
    }
    return 81;
}
int main(){
    for(int u=1,i=0;u<82;u+=2)if(u!=41){
        unit[i]=u;
        for(int x=0;x<82;x++)inv[i][x*u%82]=x;
        i++;
    }
    for(int k=0;k<64;k++){
        for(int p=0;p<82;p++)idx[p]=((k/8+1)*p+k%8)%40;
        for(int z=0;z<82;z++)for(int i=0;i<40;i++)jump[z][i]=idx[inv[i][z]];
        for(int n:{29,82}){
            Mask live=0;
            for(int p=0;p<n;p++)live|=bit(idx[p]);
            Stats s[4];
            for(int x=0;x<n;x++)for(int y=0;y<n;y++){
                int z=unit[idx[y]]*x%82,w=unit[idx[x]]*y%82;
                int v=syncset(live,z,w),worst=0;
                for(int p=0;p<n;p++){
                    int q=p,t=0;
                    Mask seen[2]={};
                    while(idx[q]!=(t%2?idx[x]:idx[y])){
                        if(seen[t%2]&bit(idx[q])){t=81;break;}
                        seen[t%2]|=bit(idx[q]);
                        q=((t%2?w:z)*inv[idx[q]][1])%82;
                        t++;
                    }
                    worst=max(worst,t);
                }
                assert(worst==v);
                int tag=2*(x!=y)+(x%41==0 || y%41==0);
                if(tag%2)assert(v<=2);
                s[tag].add(v,x,y);
            }
            for(auto& row:s)row.dump();
            if(n==82){
                Stats emissions;
                for(int z=1;z<82;z++)if(z!=41){
                    int v=syncset(live,z,z);
                    // A singleton image implies a unique fixed point.
                    int best=0;
                    for(int i=0;i<40;i++)if(live&bit(i)){
                        int u=i,t=0;
                        while(t<=40 && jump[z][u]!=u){u=jump[z][u];t++;}
                        if(v!=81){assert(t<=40);best=max(best,t);}
                    }
                    if(v!=81)assert(best==v);
                    int common=-1;
                    bool single=true;
                    for(int p=0;p<82;p++){
                        int q=p;
                        for(int t=0;t<40;t++)q=inv[idx[q]][z];
                        if(common<0)common=idx[q];
                        else single&=common==idx[q];
                    }
                    assert(single==(v!=81));
                    emissions.add(v,z,z);
                }
                emissions.dump();
            }
        }
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
