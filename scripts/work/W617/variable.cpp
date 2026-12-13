#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
using namespace std;
using Row=vector<int>;
using Packet=vector<Row>;
using Mask=uint32_t;
constexpr Mask all=(1u<<30)-1;
Mask flip(Mask v){
    v=((v&0x55555555)<<1)|((v>>1)&0x55555555);
    v=((v&0x33333333)<<2)|((v>>2)&0x33333333);
    v=((v&0x0f0f0f0f)<<4)|((v>>4)&0x0f0f0f0f);
    return __builtin_bswap32(v)>>2;
}

Mask reflect(Mask v,int y){
    if(y>58)return 0;
    auto r=flip(v);
    return y>=29?(r<<(y-29))&all:r>>(29-y);
}

vector<Mask> diffset(const Row& row,int offset){
    vector<Mask> out(row.size(),all);
    for(int t=7;t<(int)row.size();t++){
        Mask m=0;
        for(int j=t-7;j<t;j++){
            int v=(row[t]-row[j]+offset+83)%83;
            if(v<30)m|=1u<<v;
        }
        out[t]=m;
    }
    return out;
}

int first_empty(const Row& row,const vector<Mask>& diff,int o){
    Mask state[7]={all,all,all,all,all,all,all};
    for(int t=7;t<(int)row.size();t++){
        Mask p=0;
        for(auto v:state)p|=v;
        Mask z=diff[t]|reflect(p,(row[t]+o)%83);
        if(!z)return t;
        state[t%7]=z;
    }
    return -1;
}

int independent(const Row& raw,int a,int b,int c){
    // Build sets from individual candidates, including direct y-parent choices.
    vector<Mask> q(raw.size(),all);
    for(int t=7;t<(int)raw.size();t++){
        Mask z=0,input=0;
        for(int j=t-1;j>=t-7;j--){
            int x=((raw[t]-raw[j]+83)*a+b)%83;
            if(x<30)z|=1u<<x;
            input|=q[j];
        }
        int val=(raw[t]*a+c)%83;
        for(int s=0;s<30;s++){
            if(!((input>>s)&1))continue;
            int x=(val+83-s)%83;
            if(x<30)z|=1u<<x;
        }
        if(!z)return t;
        q[t]=z;
    }
    return -1;
}

void check(){
    for(int t=0;t<83;t++)for(int x=0;x<30;x++){
        int y=(83+t-x)%83;
        assert(reflect(1u<<x,t)==(y<30?1u<<y:0));
    }
}

#ifndef CONSISTENT
int main(){
    check();
    int n,m;
    while(cin>>n>>m){
        Packet raw(n);
        for(auto& row:raw){
            int k;cin>>k;
            row.resize(k);for(int& x:row)cin>>x;
        }
        for(int a=1;a<=(m?1:82);a++){
            auto packet=raw;
            for(auto& row:packet)for(auto& x:row)x=(x*a)%83;
            int open=0,zero=0,orig=0;
            Row hist(n);
            for(int b=0;b<(m?1:83);b++){
                vector<vector<Mask>> masks;
                for(auto& row:packet)masks.push_back(diffset(row,b));
                for(int c=0;c<(m?1:83);c++){
                    int i=0;
                    while(i<n){
                        int fail=first_empty(packet[i],masks[i],c);
                        assert(fail==independent(raw[i],a,b,c));
                        if(fail>=0){hist[i]++;break;}
                        i++;
                    }
                    if(i==n){
                        open++;
                        if(b==0)zero++;
                        if(!b&&!c)orig++;
                    }
                }
            }
            cout<<a<<" "<<open<<" "<<zero<<" "<<orig;
            for(auto x:hist)cout<<" "<<x;
            cout<<endl;
        }
    }
}

#endif
