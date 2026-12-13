#include <cstdio>
#include <cstdint>
#include <algorithm>
#include <iostream>
#include <vector>
#include <random>
#include <cassert>
using namespace std;
using Mask=__uint128_t;
int avail[6],orderx[83],nodes;
vector<Mask> menu[83][6];
Mask sol[27];
int bit(Mask m){
    return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));
}
int search(Mask left,int i){
    if(!left)return 1;
    if(++nodes>10000)return -1;
    int x=-1;
    for(int a:orderx)if((left>>a)&1){x=a;break;}
    assert(x>=0);
    for(int j=1;j<=5;j++){
        int k=menu[x][5].size()<2000?j:6-j;
        if(!avail[k])continue;
        for(auto m:menu[x][k])if((m&left)==m){
            sol[i]=m;
            avail[k]--;
            int ok=search(left^m,i+1);
            avail[k]++;
            if(ok)return ok;
        }
    }
    return 0;
}
int main(int argc,char**argv){
    FILE *f=fopen(argv[1],"rb"),*g=fopen(argv[2],"rb");
    assert(f&&g);
    uint64_t code;
    while(fread(&code,8,1,f)){
        if(fgetc(g)<=0)continue;
        Mask m=0;
        int k=0;
        while(code){m|=Mask(1)<<((code&127)-1);code>>=7;k++;}
        for(Mask t=m;t;t&=t-1)menu[bit(t)][k].push_back(m);
    }
    mt19937 gen(595);
    for(int i=0;i<83;i++){
        orderx[i]=i;
        for(int k=1;k<=5;k++)shuffle(menu[i][k].begin(),menu[i][k].end(),gen);
    }
    sort(orderx,orderx+83,[&](int a,int b){return menu[a][5].size()<menu[b][5].size();});
    while(cin>>avail[1]){
        for(int i=2;i<=5;i++)cin>>avail[i];
        nodes=0;
        int ok=search((Mask(1)<<83)-1,0);
        cout<<ok<<" "<<nodes;
        if(ok==1)for(auto m:sol){
            uint64_t code=0;
            while(m){code=(code<<7)|(bit(m)+1);m&=m-1;}
            cout<<" "<<code;
        }
        cout<<"\n";
    }
}
