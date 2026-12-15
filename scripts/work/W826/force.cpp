// W826 Follow-ups 3 and 7. Necessary consistency of repeated columns on a free clock.
// Both searches inspect only the current prefix of the window, never choose bits.
#include <cstdint>
#include <ctime>
#include <numeric>
#include <memory>
#include <iostream>
#include <algorithm>
#include <cassert>
using namespace std;
using B=uint32_t;
using Pair=uint64_t;
struct Cap {};
constexpr int P=9,A=30,T=80;
struct Data {
    int route,a,n,t,m,u,join,budget;
    int y[T][P],f[A][A],inv[A][82],pin[T],path[T];
    long splits=0,visited=0,steps=0,rejected=0;
    int last=-1,H;
    B to[32][2],succ[32];
    B initial(int p) const {
        return !m && p<join ? 1u : (~0u>>(32-H));
    }
    double limit,start;
    double elapsed() const { return double(clock())/CLOCKS_PER_SEC-start; }
    bool read(){
        if(!(cin>>route>>a>>n>>t>>m>>u>>join>>budget>>limit)) return false;
        assert(2<=a && a<=A && 1<=n && n<=P && t>0 && t<=T && (m==0 || (2<=m && m<=5)));
        H=m ? 1<<m : a/gcd(a,u);
        assert(H>=2 && H<=32);
        for(int h=0;h<H;h++){
            for(int z=0;z<2;z++) to[h][z]=1u<<((2*h+z)%H);
            succ[h]=to[h][0]|to[h][1];
        }
        for(int r=0;r<a;r++) for(int j=0;j<a;j++) cin>>f[r][j];
        for(int r=0;r<a;r++) for(int j=0;j<82;j++) cin>>inv[r][j];
        for(int q=0;q<t;q++) for(int p=0;p<n;p++) cin>>y[q][p];
        for(int q=0;q<t;q++) cin>>pin[q];
        return true;
    }
    void visit(int q){
        last=max(last,q);
        if ((++visited%2048)==1 && elapsed()>=limit) throw Cap{};
    }
    void extend(int &nxt){
        ++steps;
        if(++nxt==2){
            if (splits>=budget) throw Cap{};
            splits++;
        }
    }
};

// A. Reconstruct the surviving edge sets of each prefix from the end.
// A unique possible pair (emitted column, appended bit) binds that bit.
struct Reverse {
    Data &j;
    B incoming[T+1][P]{},parents[T][P]{},fit[T][A][P]{};
    int col[T][A][P][32];
    explicit Reverse(Data& data):j(data){
        for(int p=0;p<j.n;p++) incoming[0][p]=j.initial(p);
        for(int t=0;t<j.t;t++) for(int d=0;d<j.a;d++) for(int p=0;p<j.n;p++)
            for(int h=0;h<j.H;h++){
                int x=j.inv[(d+j.u*h)%j.a][j.y[t][p]];
                col[t][d][p][h]=x;
                if(x>=0) fit[t][d][p]|=1u<<h;
            }
    }
    bool consistent(int q){
        B must[2]={},viable[P]{};
        for(int p=0;p<j.n;p++) viable[p]=parents[q][p];
        for(int t=q-1;t>=0;t--){
            B keep[P]{};
            for(int p=0;p<j.n;p++){
                B s=parents[t][p];
                while(s){
                    int h=__builtin_ctz(s);
                    s&=s-1;
                    if(viable[p]&j.succ[h]) keep[p]|=1u<<h;
                }
                if(!keep[p]) return false;
            }
            if(t==0){
                for(int p=1;p<j.join;p++) keep[0]&=keep[p];
                if(!keep[0]) return false;
                for(int p=1;p<j.join;p++) keep[p]=keep[0];
            }
            for(int p=0;p<j.n;p++){
                int forced=-1;
                for(B s=keep[p];s;s&=s-1){
                    int h=__builtin_ctz(s);
                    B flags=bool(viable[p]&j.to[h][0])+2*bool(viable[p]&j.to[h][1]);
                    if(flags==3){ forced=-1; break; }
                    int tag=2*col[t][j.path[t]][p][h]+int(flags-1);
                    if(forced>=0 && forced!=tag){ forced=-1; break; }
                    forced=tag;
                }
                if(forced>=0){
                    must[forced%2]|=1u<<(forced/2);
                    if(must[0]&must[1]) return false;
                }
                viable[p]=keep[p];
            }
        }
        return true;
    }
    bool run(int q=0){
        if(q==j.t) return true;
        j.visit(q);
        int next=0;
        for(int d=0;d<j.a;d++){
            if(j.pin[q]>=0 && j.pin[q]!=d) continue;
            bool ok=true;
            for(int p=0;p<j.n;p++){
                B x=incoming[q][p]&fit[q][d][p];
                if(!x){ ok=false; break; }
                parents[q][p]=x;
            }
            if(!ok) continue;
            if(q==0){
                B z=parents[0][0];
                for(int p=1;p<j.join;p++) z&=parents[0][p];
                if(!z) continue;
                for(int p=0;p<j.join;p++) parents[0][p]=z;
            }
            j.extend(next);
            j.path[q]=d;
            if(!consistent(q)){ ++j.rejected; continue; }
            for(int p=0;p<j.n;p++){
                B out=0;
                for(B x=parents[q][p];x;x&=x-1)
                    out|=j.succ[__builtin_ctz(x)];
                incoming[q+1][p]=out;
            }
            if(run(q+1)) return true;
        }
        return false;
    }
};

// B. For each panel and incoming history retain requirements common to
// every path reaching it. Merge alternative paths by AND. Reject if
// even the common requirements across panels force incompatible bits.
struct Along {
    Data& j;
    struct Step { B ok=0; Pair mark[32]{}; };
    Step table[T][A][P]{};
    struct Pool { B live; Pair req[32]; };
    Pool layers[T+1][P]{};
    explicit Along(Data &data):j(data){
        for(int p=0;p<j.n;p++){
            layers[0][p].live=j.initial(p);
            for(int r=0;r<j.a;r++) for(int t=0;t<j.t;t++){
                auto it=find(j.f[r],j.f[r]+j.a,j.y[t][p]);
                if(it==j.f[r]+j.a) continue;
                int x=int(it-j.f[r]);
                for(int h=0;h<j.H;h++){
                    Step &s=table[t][(r+j.a-(j.u*h)%j.a)%j.a][p];
                    s.ok|=1u<<h;
                    s.mark[h]=Pair(1)<<x;
                }
            }
        }
    }
    bool run(int t=0){
        if(t==j.t) return true;
        j.visit(t);
        int num=0;
        for(int d=j.a-1;d>=0;--d){
            if(j.pin[t]>=0 && j.pin[t]!=d) continue;
            B live[P]{};
            auto &l=layers[t];
            auto &step=table[t][d];
            int p=0;
            for(;p<j.n;p++){
                live[p]=l[p].live&step[p].ok;
                if(!live[p]) break;
            }
            if(p!=j.n) continue;
            if(!t){
                for(int i=1;i<j.join;i++) live[0]&=live[i];
                if(!live[0]) continue;
                for(int i=1;i<j.join;i++) live[i]=live[0];
            }
            j.extend(num);
            Pair forced=0;
            for(int i=0;i<j.n;i++){
                Pair common=~Pair(0);
                for(B s=live[i];s;s&=s-1) common&=l[i].req[__builtin_ctz(s)];
                forced|=common;
            }
            if(forced&(forced>>32)){ ++j.rejected; continue; }
            bool valid=true;
            for(int i=0;i<j.n;i++){
                Pool &z=layers[t+1][i];
                z.live=0;
                for(B s=live[i];s;s&=s-1){
                    int h=__builtin_ctz(s);
                    for(int bit=0;bit<2;bit++){
                        int k=((h<<1)|bit)%j.H;
                        Pair more=forced|l[i].req[h]|(step[i].mark[h]<<(32*bit));
                        if(more&(more>>32)) continue;
                        if(z.live&(1u<<k)) z.req[k]&=more;
                        else z.req[k]=more;
                        z.live|=1u<<k;
                    }
                }
                if(!z.live){ valid=false; break; }
            }
            if(!valid){ ++j.rejected; continue; }
            j.path[t]=d;
            if(run(t+1)) return true;
        }
        return false;
    }
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(;;){
        Data j;
        if(!j.read()) break;
        j.start=double(clock())/CLOCKS_PER_SEC;
        int ret;
        try {
            if(j.route==0){
                ret=make_unique<Reverse>(j)->run();
            } else {
                ret=make_unique<Along>(j)->run();
            }
        } catch(Cap&){ ret=-1; }
        cout<<ret<<' '<<j.splits<<' '<<j.visited<<' '<<j.steps<<' '<<j.rejected<<' '<<j.last<<' '<<j.elapsed();
        if(ret==1) for(int t=0;t<j.t;t++) cout<<' '<<j.path[t];
        cout<<endl;
    }
}
