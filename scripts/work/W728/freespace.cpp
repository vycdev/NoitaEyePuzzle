// Full period, no pad or bit test. Screen 4 traces together using 16-bit lanes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
using namespace std;
using U=uint64_t;
using Deck=array<unsigned char,82>;
constexpr unsigned P=2147483647;
struct Trace{
    int n[9],y[9][192]{},required;
    int prev[82][512]{},succ[82][512]{},size[82]{};
    U counts[2][2][5]{};
    void full(int dir,int low,const Deck &code){
        U *stat=counts[dir][low];
        bool hit=false,gap=false;
        for(int v=0;v<=80;v++){
            int total=0,worst=0;
            bool valid=true;
            for(int panel=0;panel<9 && valid;panel++){
                int run=0,w=0,l=0;
                bool last=false;
                for(int t=0;t<n[panel] && valid;t++){
                    int z=code[y[panel][t]];
                    if(z==81)z=v;
                    for(int i=0;i<4;i++){
                        int d=low?z%3:z/27;
                        z=low?z/3:(3*z)%81;
                        w=3*w+d;
                        if(++l==3){
                            bool space=w==26;
                            if(space && last)valid=false;
                            last=space;
                            total+=space;
                            run=space?0:run+1;
                            worst=max(worst,run);
                            l=w=0;
                        }
                    }
                }
            }
            if(valid && total>=required){
                hit=true;
                gap|=worst<=40;
                if(gap)break;
            }
        }
        stat[3]+=hit;
        stat[4]+=gap;
    }
    void test(int dir,int low,int cap,const Deck &code,const Deck &slot){
        U*stat=counts[dir][low];
        stat[0]++;
        int spare=cap-required;
        // A middle slot starting 22 or ending 22 also needs the adjoining trit.
        for(int t=0;t<8;t++){
            for(int j=0;j<2;j++) {
                int g=slot[j?8+9*t:72+t];
                const int* neighbors=(low^j)?succ[g]:prev[g];
                for(int i=0;i<size[g];i++){
                    int z=neighbors[i];
                    int c=z<0?0:code[z];
                    if(c!=81 && (j? c<54 : c%3!=2)) if(--spare<0)return;
                }
            }
        }
        stat[1]++;
        for(int g:{slot[80],slot[81]}) for(int i=0;i<size[g];i++){
            int a=code[prev[g][i]],b=succ[g][i]<0?0:code[succ[g][i]];
            if(low)swap(a,b);
            if(a!=81 && b!=81 && a%3!=2 && b<54)if(--spare<0)return;
        }
        stat[2]++;
        full(dir,low,code);
    }
};
static Trace traces[4];
static U A[82],M[82],D[82],bias=0;
static inline void check(int dir,const Deck &code,const Deck &slot){
    int u=slot[80],v=slot[81];
    U m=M[u]+M[v]+A[u]+A[v]+D[u]+D[v];
    for(int k=0;k<8;k++)m+=M[slot[k+72]]+M[slot[8+9*k]];
    U h=m+A[slot[78]]+A[slot[79]]+D[slot[26]]+D[slot[53]];
    U l=m+D[slot[78]]+D[slot[79]]+A[slot[26]]+A[slot[53]];
    U ok=((h+bias)|(l+bias))&0x8000800080008000ULL;
    while(ok){
        int j=__builtin_ctzll(ok)/16;
        int high=(h>>(16*j))&65535,low=(l>>(16*j))&65535;
        if(high>=traces[j].required)traces[j].test(dir,0,high,code,slot);
        if(low>=traces[j].required)traces[j].test(dir,1,low,code,slot);
        ok&=ok-1;
    }
}
int main(){
    unsigned state;
    U limit; cin>>state>>limit;
    for(int j=0;j<4;j++){
        auto &r=traces[j];
        int total=0;
        U one=U(1)<<(16*j);
        for(int panel=0;panel<9;panel++){
            int n;cin>>n; r.n[panel]=n;
            int *y=r.y[panel];
            assert(n<190);
            for(int i=0;i<n;i++)cin>>y[i];
            for(int i=0;i<n;i++){
                int s=y[i];
                if(i%3==0)A[s]+=one;
                else if(i%3==2)D[s]+=one;
                else {
                    M[s]+=one;
                    r.prev[s][r.size[s]]=y[i-1];
                    r.succ[s][r.size[s]++]=(i+1<n?y[i+1]:-1);
                }
            }
            total+=4*n/3;
        }
        r.required=(total+9)/10;
        bias+=one*(32768-r.required);
    }
    assert(cin);
    Deck identity{};
    for(int i=0;i<82;i++)identity[i]=i;
    unsigned rolls[16384+81];
    for(U first=0;first<limit;first+=16384) {
        if(clock()>1600.*CLOCKS_PER_SEC)return 3;
        int n=min<U>(16384,limit-first);
        for(int t=0;t<n+80;t++){
            U z=U(state)*16807;
            state=(z&P)+(z>>31);
            if(state>=P)state-=P;
            rolls[t]=state;
        }
        state=rolls[n-1];
        for(int t=0;t<n;t++){
            Deck q=identity,inv;
            for(int i=81;i>0;i--){
                U v=U(i)*rolls[t+81-i]+(P/2);
                int k=(v+(v>>31)+1)>>31;
                swap(q[i],q[k]);
                inv[q[i]]=i;
            }
            inv[q[0]]=0;
            check(0,inv,q);check(1,q,inv);
        }
    }
    for(auto &r:traces)for(auto &a:r.counts)for(auto &b:a){
        for(U x:b)cout<<x<<" ";
        cout<<"\n";
    }
    cerr<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
