#include <iostream>
#include <vector>
#include <cassert>
#include <array>
using namespace std;
struct Item{
    int p,g,n,stem=0;
    array<unsigned char,64> sign{},freq{};
    vector<int> types,locks;
    unsigned long long all=0,free=0,lock=0;
    void read(bool source){
        cin>>p>>g>>n;
        int length=0;
        for(int i=0;i<n;++i){
            int t,x,f,w;cin>>t>>x>>f>>w;
            assert(t<64 && x<83);
            if(!sign[t])types.push_back(t);
            sign[t]=x+1;all|=1ULL<<t;
            if(f){free|=1ULL<<t;freq[t]++;}
            else{
                locks.push_back(t);lock|=1ULL<<t;
                if(length<3){
                    stem=stem*64+t+1;
                    length+=w;
                    if(length>3)stem=0;
                }
            }
        }
        assert(length>=3);
    }
};
struct Stats{
    long long total=0,common=0,quota=0;
    long long counts[3][44]{};
    void add(bool same,bool lock,bool stem,int credit){
        ++total;common+=same;quota+=same&&credit>=4;
        counts[0][credit]++;
        if(lock)counts[1][credit]++;
        if(stem)counts[2][credit]++;
    }
    void dump(){
        cout<<total<<' '<<common<<' '<<quota<<'\n';
        for(auto& row:counts){for(auto x:row)cout<<x<<' ';cout<<'\n';}
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vector<Item> v[2];
    for(int k=0;k<2;k++){
        int n;cin>>n;v[k].resize(n);
        for(auto& w:v[k])w.read(!k);
    }
    Stats plain,gap;
    for(auto& a:v[0])for(auto& b:v[1])if(a.p!=b.p){
        unsigned long long mask=a.all&b.all,ok=0;
        while(mask){
            int t=__builtin_ctzll(mask);
            if(a.sign[t]==b.sign[t])ok|=1ULL<<t;
            mask&=mask-1;
        }
        bool same=ok==(a.all&b.all), lock=(a.lock&b.lock&ok)!=0;
        bool stem=a.stem && a.stem==b.stem;
        if(stem)for(int z=a.stem;z;z=(z-1)/64){
            int t=(z-1)%64;
            if(!(ok>>t&1))stem=false;
        }
        int credit=0;
        mask=ok&a.free&b.free;
        while(mask){
            credit+=b.freq[__builtin_ctzll(mask)];
            mask&=mask-1;
        }
        if(!a.g&&!b.g)plain.add(same,lock,stem,credit);
        gap.add(same,lock,stem,credit);
    }
    plain.dump();gap.dump();
}
