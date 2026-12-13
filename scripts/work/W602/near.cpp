#include <algorithm>
#include <vector>
#include <array>
#include <cstdint>
#include <cassert>
using namespace std;
struct Bits{
    uint64_t a,b,c;
    Bits operator&(Bits r) const {return {a&r.a,b&r.b,c&r.c};}
    Bits operator|(Bits r) const {return {a|r.a,b|r.b,c|r.c};}
    int pop() const{return __builtin_popcountll(a)+__builtin_popcountll(b)+__builtin_popcountll(c);}
};
struct Packet{
    Bits bag[21][136];
    Packet(int n,const unsigned char *z){
        int base[83]{},cnt[83]{};
        for(int i=0;i<n;i++)cnt[z[i]]++;
        for(int i=1;i<83;i++)base[i]=base[i-1]+cnt[i-1];
        for(int i=0;i<n;i++){
            int seen[83]={};Bits v{};
            for(int j=0;j<20 && i+j<n;j++){
                int x=z[i+j],k=base[x]+seen[x]++;
                (k<64?v.a:k<128?v.b:v.c)|=uint64_t(1)<<(k%64);
                bag[j+1][i]=v;
            }
        }
    }
};
struct Group {int len,freq,pos[32];};
static inline int cost(const Packet& z,const Group &g){
    int l=g.len,f=g.freq;
    const auto *v=z.bag[l];
    Bits a=v[g.pos[0]],b=v[g.pos[1]];
    if(f==2)return l-(a&b).pop();
    if(f==3){
        Bits c=v[g.pos[2]];
        return 2*l-min(l,((a&b)|((a|b)&c)).pop())-(a&b&c).pop();
    }
    Bits layers[32];
    layers[0]=a|b;
    layers[1]=a&b;
    for(int i=2;i<f;i++){
        Bits t=v[g.pos[i]];
        layers[i]=layers[i-1]&t;
        for(int j=i-1;j>=1;j--)layers[j]=layers[j]|(layers[j-1]&t);
        layers[0]=layers[0]|t;
    }
    int score=(f-1)*l;
    for(int i=1;i<f;i++)score-=min(l,layers[i].pop());
    return score;
}
static vector<Packet> bank;
extern "C" void setbank(int n,int width,const unsigned char *data){
    bank.clear();bank.reserve(n);
    for(int i=0;i<n;i++)bank.emplace_back(width,data+i*width);
}
extern "C" void minima(int n,int *lengths,int *tags,int *priority,int nw,int *windows,int *out){
    vector<int> freq(n),index(n);
    int order[136];
    Group groups[68]{};
    fill(out,out+bank.size(),999);
    for(int q=0;q<nw;q++){
        int i=windows[2*q],j=windows[2*q+1];
        for(int t=i;t<j;t++){freq[tags[t]]++;index[tags[t]]=-1;order[t-i]=t;}
        if(priority)sort(order,order+(j-i),[&](int a,int b){return priority[a]<priority[b];});
        int g=0,at=0;
        for(int k=0;k<j-i;k++){
            int t=order[k],x=tags[t],l=lengths[t];
            if(freq[x]>1){
                if(index[x]<0){index[x]=g;groups[g].len=l;groups[g++].freq=0;}
                auto& a=groups[index[x]];
                assert(a.freq<32);a.pos[a.freq++]=at;
            }
            at+=l;
        }
        for(int t=i;t<j;t++)freq[tags[t]]=0;
        int best=0;
        for(int h=1;h<g;h++)if(groups[h].len*(groups[h].freq-1)>groups[best].len*(groups[best].freq-1))best=h;
        if(best)swap(groups[best],groups[0]);
        for(int u=0;u<(int)bank.size();u++){
            int sum=0;
            for(int h=0;h<g && sum<out[u];h++)sum+=cost(bank[u],groups[h]);
            if(sum<out[u])out[u]=sum;
        }
    }
}
