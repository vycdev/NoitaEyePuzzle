// W791 literal two-way check adapted to the W814 after-gather exchange.
// One call per d and packet. No names are guessed.
#include "../W798/banks.hpp"
#include <cstring>
#include <set>
#include <string>
using namespace std;
constexpr int N=83;
using D=array<Byte,N>;
struct Stats {
    int total=0,all=0;
    int fill[31]{};
    int stop[142]{}; // legal reads before failure
    int outside[9]{},best[9]{},whole[9]{};
};
static_assert(sizeof(Stats)==202*sizeof(int));
struct Hit {
    int key,start,f,h;
    int text[142];
};
static_assert(sizeof(Hit)==146*sizeof(int));

extern "C" void law(const Byte *B,const Byte *s,const Byte *q,int d,
    const Byte *keys,const Byte *marks,const Byte *obs,Stats *stats,int *counts,
    Hit *hits, int maxhits,int select,int onlystart,int onlyframe){
    D where{},inv{},pos[N],gather[N];
    for(int j=0;j<N;j++) {where[B[j]]=j; inv[s[j]]=j;}
    for(int r=0;r<N;r++){
        int x=q[r],y=q[(r+d)%N];
        copy(s,s+N,gather[r].begin());
        swap(gather[r][x],gather[r][y]);
        for(int i=0;i<N;i++){
            int z=inv[i];
            pos[r][i]=z==x?y:z==y?x:z;
            assert(gather[r][pos[r][i]]==i);
        }
    }
    set<string> distinct;
    int nh=0;
    for(int key=0;key<32;key++) {
        if(select>=0 && select!=key) continue;
        int n=key<16?27:30;
        const Byte *order=keys+30*key,*on=marks+30*key;
        for(int start=0;start<N;start++){
            if(onlystart>=0 && start!=onlystart) continue;
            Wide bank=0,land=0;
            D letter{},slot{},active{};
            int a=0;
            for(int i=0;i<N && a<n;i++){
                int r=q[(start+i)%N],z=on[a]?pos[r][r]:inv[r];
                if((land&bit(r)) || (bank&bit(z)) || r==z) continue;
                letter[r]=order[a];slot[order[a]]=r;active[r]=on[a];
                bank|=bit(r);land|=bit(z);a++;
            }
            // Independent direct scan. Gather row u of reader r must
            // have u[j] != r at every old or new reader j and vice versa.
            int used=0,cursor=start;
            D readers{};
            for(int i=0;i<N && used<n;i++){
                int r=q[cursor];
                if(++cursor==N) cursor=0;
                const Byte *u=on[used]?gather[r].data():s;
                bool ok=u[r]!=r;
                for(int l=0;l<used && ok;l++){
                    int j=readers[l];
                    ok=u[j]!=r && (on[l]?gather[j][r]:s[r])!=j;
                }
                if(ok){
                    assert(used<a && slot[order[used]]==r && active[r]==on[used]);
                    readers[used++]=r;
                }
            }
            assert(used==a);
            if(a==n){
                string sig;
                for(int c=0;c<n;c++){
                    int r=slot[c];
                    sig.push_back(r); sig.push_back(active[r]);
                }
                distinct.insert(sig);
            }
            for(int f:{1,3}){
                if(onlyframe && f!=onlyframe) continue;
                Stats &v=stats[(f/2)*4+(key/16)*2+key%2];
                v.total++;
                v.fill[a]++;
                if(a<n) continue;
                int whole=0;
                for(int h=0;h<9;h++){
                    const Byte *row=obs+143*h;
                    int len=*row++;
                    // Position query and separate literal forward encryption.
                    D deck;
                    copy(B,B+N,deck.begin());
                    const Byte *past[142];
                    Byte text[142];
                    int t=0;
                    while(t+f<len){
                        int g=row[f+t],x=where[g];
                        for(int k=0;k<t;k++) x=past[k][x];
                        assert(deck[x]==g);
                        if(!(bank&bit(x))){
                            for(int l=0;l<n;l++) assert(deck[readers[l]]!=g);
                            break;
                        }
                        int c=letter[x],j=slot[c];
                        assert(j==x && deck[j]==g);
                        text[t]=c;
                        past[t]=active[x]?pos[x].data():inv.data();
                        D tmp;
                        for(int k=0;k<N;k++) tmp[k]=deck[s[k]];
                        if(active[j]) swap(tmp[q[j]],tmp[q[(j+d)%N]]);
                        deck=tmp; t++;
                    }
                    v.best[h]=max(v.best[h],t);
                    if(!t) v.outside[h]++;
                    if(f+t<len){v.stop[t]++;continue;}
                    assert(nh<maxhits);
                    auto &hit=hits[nh++];
                    hit.key=key; hit.start=start; hit.f=f; hit.h=h;
                    copy(text,text+t,hit.text);
                    v.whole[h]++;whole++;
                }
                if(whole==9) v.all++;
            }
        }
    }
    counts[0]=distinct.size();
    counts[1]=nh;
}

// Baseline count only. This check is not a necessary condition once
// the post-gather exchange is allowed to move the printed card.
extern "C" void unmarked(const Byte *s,int a,uint64_t *z){
    Wide v=transfer(N,a,s,0,0);
    assert(v==components(N,a,s,0,0));
    z[0]=uint64_t(v);z[1]=uint64_t(v>>64);
}
