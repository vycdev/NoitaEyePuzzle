// All ordered wrong coefficient comparisons. Input: band, runo, alphabet ranks.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
#include <cassert>
using namespace std;
using U = uint64_t;
struct Census {
    long long price[95]{}, prefix[49]{};
    array<int,4> costly{}, longest{};
    int least = 95, most = -1;
    void add(int song,int pos,int key,int trial,int bad,int good) {
        ++price[bad]; ++prefix[good];
        array<int,4> id{song,pos,key,trial};
        if(bad<least || (bad==least && id<costly)) least=bad,costly=id;
        if(good>most || (good==most && id<longest)) most=good,longest=id;
    }
    void dump() {
        for(auto n:price) cout<<n<<' ';
        for(auto n:prefix) cout<<n<<' ';
        for(auto n:costly) cout<<n<<' ';
        for(auto n:longest) cout<<n<<' ';
        cout<<'\n';
    }
} stats[4];

void direct(Census& c,int id,int start,const int* text) {
    for(int key=0;key<64;key++){
        int a=1+key/8,b=1+key%8;
        int z[98]={};
        for(int i=2;i<=96;i+=2){
            z[i]=(text[i-1]+z[i-2]+a*(text[i]+z[i-1]))%82;
            z[i+1]=(text[i]+z[i-1]+b*z[i])%82;
        }
        for(int trial=0;trial<64;trial++) if(key!=trial){
            int d=1+trial/8,e=1+trial%8;
            U x=0,y=0;
            for(int i=2;i<=96;i+=2){
                int w=(z[i+1]+656-e*z[i])%82;
                int first=(z[i]+738-d*w-z[i-2])%82;
                int second=(w+82-z[i-1])%82;
                x=(x<<1)|(first>=29);
                y=(y<<1)|(second>=29);
            }
            // Bit zero is pair 48. A tetragram ending at y_i includes
            // both i-1 and i. At x_i it includes y_(i-2), pair i-1, x_i.
            U both=x|y;
            U mask=(U(1)<<47)-1;
            int bad=__builtin_popcountll((both|(both>>1))&mask)
                   +__builtin_popcountll((x|(both>>1)|(y>>2))&mask);
            c.add(id,start,key,trial,bad,both?__builtin_clzll(both)-16:48);
        }
    }
}

U leftbad[82][82][82], rightbad[82][82][82];
void init(){
    for(int r=0;r<82;r++) for(int s=0;s<82;s++) for(int h=0;h<82;h++)
        for(int j=0;j<64;j++){
            int a=1+j/8,b=1+j%8;
            if(((1+a*b)*r-a*s-h+820)%82>=29) leftbad[r][s][h]|=U(1)<<j;
            if((s-b*r-h+820)%82>=29) rightbad[r][s][h]|=U(1)<<j;
        }
}
void parallel_count(Census& c,int id,int start,const int* text){
    for(int key=63;key>=0;--key){
        int a=1+key/8,b=1+key%8;
        int u=0,v=0;
        U bits[7]={}, tail[3]={}, remaining=~(U(1)<<key);
        int good[64];
        fill(good,good+64,48);
        for(int k=0;k<48;k++){
            int x=text[2*k+1]+u,y=text[2*k+2]+v;
            int r=(x+a*y)%82,s=(b*x+(1+a*b)*y)%82;
            U l=leftbad[r][s][u], h=rightbad[r][s][v];
            u=r; v=s;
            U newbad=(l|h)&remaining;
            remaining^=newbad;
            while(newbad){
                good[__builtin_ctzll(newbad)]=k;
                newbad&=newbad-1;
            }
            for(U w:{l,h}){
                if(k){
                    U add=w|tail[0]|tail[1]|tail[2];
                    for(int i=0;i<7;i++){
                        U carry=bits[i]&add;
                        bits[i]^=add;
                        add=carry;
                    }
                }
                tail[2]=tail[1]; tail[1]=tail[0]; tail[0]=w;
            }
        }
        for(int j=0;j<64;j++) if(j!=key){
            int bad=0;
            for(int i=6;i>=0;--i) bad=2*bad+((bits[i]>>j)&1);
            c.add(id,start,key,j,bad,good[j]);
        }
    }
}

int main(int argc,char** argv){
    bool replay=argc>1;
    if(replay) init();
    int band,id,n;
    while(cin>>band>>id>>n){
        vector<int> data(n);
        for(auto& x:data) cin>>x;
        for(int i=0;i+98<=n;i++){
            if(i%256==0 && clock()>900.0*CLOCKS_PER_SEC) return 2;
            (replay?parallel_count:direct)(stats[band],id,i,&data[i]);
        }
        cerr<<band<<" "<<id<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    for(auto& c:stats) c.dump();
    cout<<double(clock())/CLOCKS_PER_SEC<<endl;
}
