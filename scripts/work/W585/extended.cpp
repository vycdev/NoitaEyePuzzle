// Read packets of 1018 bytes, emit four two-arm scores plus count and maximum.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
using namespace std;

using Order = array<int,6>;
struct Step { unsigned char h,word,head; };
Step trans[9][226];
int lengths[]={97,101,116,100,135,122,117,118,112};
int n=0;
Order orders[720];
unsigned char packet[1018];

void init(){
    orders[n++]={1,4,2,8,5,7};
    Order o={1,2,4,5,7,8};
    do {if(o!=orders[0]) orders[n++]=o;} while(next_permutation(o.begin(),o.end()));
    assert(n==720);
    for(int d:orders[0]) for(int i=0;i<226;i++){
        int y=i-82,q=0;
        while(83*q<y || (83*q-y)%d) ++q;
        int p=(83*q-y)/d;
        assert(0<=p && p<83 && q<=9);
        trans[d][i]={(unsigned char)q,(unsigned char)(p<30||p>=68),(unsigned char)(p<30)};
    }
}

// Quick scorer for order controls, only longest mixed-case run required.
int longest(const Order &order, int b){
    int best=0;
    const unsigned char *src=packet;
    for(int len:lengths){
        int h=0,run=0;
        for(int t=0;t<len;t++){
            auto x=trans[order[t%6]][82-src[t]+b*t+h];
            h=x.h;
            run=x.word*(run+1);
            best=max(best,run);
        }
        src+=len;
    }
    return best;
}

array<int,4> both(const Order &order){
    array<int,4> scores={};
    for(int b:{0,1}){
        int pos=0, v[2][9]={};
        for(int j=0;j<9;j++){
            int h=0,r=0,s=0;
            for(int t=0;t<lengths[j];t++){
                auto x=trans[order[t%6]][82-packet[pos++]+b*t+h];
                h=x.h;
                r=(r+1)*x.word;
                s=(s+1)*x.head;
                v[0][j]=max(v[0][j],r);
                v[1][j]=max(v[1][j],s);
            }
        }
        for(int i:{0,1}){
            sort(v[i],v[i]+9);
            scores[i*2]=max(scores[i*2],v[i][8]);
            scores[i*2+1]=max(scores[i*2+1],v[i][6]);
        }
    }
    return scores;
}

int main(){
    init();
    while(fread(packet,1,1018,stdin)==1018){
        auto s=both(orders[0]);
        int ge=1,largest=s[0];
        for(int j=1;j<720;j++){
            int z=max(longest(orders[j],0),longest(orders[j],1));
            ge+=z>=s[0];
            largest=max(largest,z);
        }
        printf("%d %d %d %d %d %d\n",s[0],s[1],s[2],s[3],ge,largest);
    }
}
