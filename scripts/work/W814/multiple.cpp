// Several offsets available at every read. Only necessary conditions.
#include "../W798/banks.hpp"
#include <numeric>
#include <set>
#include <tuple>
#include <cstring>
using namespace std;
namespace {
constexpr int N=83,T=16;
using Deck=array<Byte,N>;
int first(Wide x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int sizeOf(Wide x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
bool single(Wide x){return x && !(x&(x-1));}
struct Input {
    int n,H,L;
    const Byte *b,*s,*q,*row[9];
    Deck inv{},where{},index{},back[T+1]{},step[T+1]{};
    Wide all;
    int rep[T][9];
    vector<Wide> need;
    Input(int n,int H,int L,const Byte* b,const Byte* s,const Byte* q,const Byte* w):
      n(n),H(H),L(L),b(b),s(s),q(q),all(bit(n)-1){
        assert(H<=9 && L<=T);
        for(int h=0;h<H;h++) row[h]=w+h*L;
        for(int i=0;i<n;i++){
            inv[s[i]]=i; where[b[i]]=i; index[q[i]]=i;
            back[0][i]=step[0][i]=i;
        }
        for(int t=1;t<=L;t++) for(int i=0;i<n;i++){
            back[t][i]=back[t-1][s[i]];
            step[t][i]=inv[step[t-1][i]];
        }
        for(int t=0;t<L;t++) for(int h=0;h<H;h++){
            int j=0;
            while(memcmp(row[j],row[h],t+1)) j++;
            rep[t][h]=j;
        }
        clauses();
    }
    void clauses(){
        // Route A uses powers of S in reset coordinates. Route B
        // follows the card through literal unmarked gathers.
        Wide allSteps=all^1;
        vector<pair<int,Wide>> events;
        for(int h=0;h<H;h++){
            Wide a=0,c=0;
            Deck deck{};
            copy(b,b+n,deck.begin());
            int old[T];
            for(int t=0;t<L;t++){
                int v=where[row[h][t]];
                int r=step[t][v];
                old[t]=find(deck.begin(),deck.begin()+n,row[h][t])-deck.begin();
                assert(r==old[t]);
                for(int j=0;j<t;j++){
                    int x=step[j+1][v];
                    int p=step[j][where[row[h][j]]];
                    int d=(index[x]+n-p)%n;
                    a|=d?bit(d):allSteps;
                }
                int x=v;
                for(int j=0;j<t;j++){
                    x=find(s,s+n,x)-s;
                    int k=find(q,q+n,x)-q;
                    c|=k==old[j]?allSteps:bit((k-old[j]+n)%n);
                }
                assert(a==c);
                if(a==allSteps) break;
                events.push_back({r,a});
                Deck temp=deck;
                for(int j=0;j<n;j++) deck[j]=temp[s[j]];
            }
        }
        set<Wide> distinct;
        for(auto [r,c]:events) for(auto [j,k]:events){
            if(inv[r]!=j){assert(s[j]!=r);continue;}
            if(q[r]==j) continue; // Any nonzero offset can change this landing.
            Wide req=c|k|bit((index[j]+n-r)%n);
            Wide direct=c|k;
            for(int d=1;d<n;d++){
                int i=q[(r+d)%n];
                int src=j==i?q[r]:j==q[r]?i:j;
                if(s[src]!=r) direct|=bit(d);
            }
            assert(req==direct);
            if(req!=allSteps) distinct.insert(req);
        }
        vector<Wide> sorted(distinct.begin(),distinct.end());
        sort(sorted.begin(),sorted.end(),[](Wide a,Wide b){return sizeOf(a)<sizeOf(b);});
        for(Wide c:sorted){
            bool redundant=false;
            for(Wide u:need) if(!(u&~c)) {redundant=true;break;}
            if(!redundant) need.push_back(c);
        }
    }
};
struct Bound {
    const Input &p;
    int n,K;
    int D[5]{};
    Wide allowed[9][T],must=0,ban=0;
    int passes=0;
    Bound(const Input&p,Wide distances):p(p),n(p.n),K(1){
        for(Wide v=distances;v;v&=v-1) D[K++]=first(v);
        for(int h=0;h<p.H;h++) for(int t=0;t<p.L;t++) allowed[h][t]=p.all;
    }
    // Two routes. Given legal previous readers and moves, follow a
    // requested card through the preceding clocks. Independently track
    // every possible slot occupant in unshuffled reset coordinates.
    // Cheap sufficient contradiction. Slot motion is allowed even if
    // incompatible with the printed card or with an earlier landing.
    bool quick(){
        Wide forced=0,avoid=0;
        int ds[4];
        for(int k=1;k<K;k++) ds[k-1]=D[k];
        Wide prev[9][T],touched[9][T],extra[9][T][N];
        // At one step a slot can move either as the anchor or partner.
        // Build incidence from the partner index as well as by forward pairs.
        Wide incoming[N]{};
        for(int u=0;u<n;u++){
            int y=p.q[u];
            incoming[y]=bit(u);
            for(int k=0;k<K-1;k++) incoming[y]|=bit(u>=ds[k]?u-ds[k]:u+n-ds[k]);
        }
        for(int t=0;t<p.L;t++) for(int h=0;h<p.H;h++){
            if(p.rep[t][h]!=h){
                int z=p.rep[t][h];
                prev[h][t]=prev[z][t];
                // All earlier transitions are shared too. Later paths
                // address them through the representative at that step.
                continue;
            }
            Wide rr=bit(p.where[p.row[h][t]]);
            for(int j=0;j<t;j++){
                int hh=p.rep[j][h];
                Wide next=0;
                for(Wide u=rr;u;u&=u-1){
                    int y=p.inv[first(u)];
                    next|=bit(y);
                    Wide inc=incoming[y]&prev[hh][j];
                    bool change=touched[hh][j]&bit(y);
                    assert(change==bool(inc));
                    if(!change) continue;
                    Wide z=0;
                    for(;inc;inc&=inc-1){
                        int r=first(inc);
                        if(p.q[r]==y){
                            for(int l=1;l<K;l++) z|=bit(p.q[(r+D[l])%n]);
                        }else z|=bit(p.q[r]);
                    }
                    assert(z==extra[hh][j][y]);
                    next|=z;
                }
                rr=next;
                if(sizeOf(rr)>6) return false;
            }
            prev[h][t]=rr;
            if(single(rr)){
                int r=first(rr);
                forced|=rr;
                int dest=p.inv[r];
                bool fixed=!(rr&incoming[dest]);
                bool changed=false;
                for(int l=1;l<K;l++)
                    changed|=dest==p.q[r] || dest==p.q[(r+D[l])%n];
                assert(fixed==!changed);
                if(fixed) avoid|=bit(dest);
                if(avoid&forced) return true;
            }
            Wide hit=0;
            auto pair=[&](int a,int b){
                if(hit&bit(a)) extra[h][t][a]|=bit(b);
                else {extra[h][t][a]=bit(b);hit|=bit(a);}
            };
            for(Wide u=rr;u;u&=u-1){
                int r=first(u),x=p.q[r];
                for(int l=1;l<K;l++){
                    int y=p.q[(r+D[l])%n];
                    pair(x,y);pair(y,x);
                }
            }
            touched[h][t]=hit;
        }
        return false;
    }
    // Optionally use one arbitrary endpoint pair, including equal ends.
    int test(const Byte *truth=nullptr,const Byte *leftEnd=nullptr,const Byte *rightEnd=nullptr) {
        const Byte *lefts=leftEnd?leftEnd:p.q;
        auto partner=[&](int r,int k){
            if(rightEnd) return k?int(rightEnd[r]):int(lefts[r]);
            return int(p.q[(r+D[k])%n]);
        };
        bool again=true;
        while(again && passes<12){
            passes++;
            again=false;
            Wide occupied[9][N],options[9][T][5];
            for(int h=0;h<p.H;h++) for(int i=0;i<n;i++) occupied[h][i]=bit(p.b[i]);
            for(int t=0;t<p.L;t++) for(int h=0;h<p.H;h++){
                auto w=p.row[h];
                Wide g=bit(w[t]);
                Wide *state=occupied[h];
                Wide rset=0;
                for(int j=0;j<n;j++) if(state[p.back[t][j]]&g) rset|=bit(j);
                // Position calculation uses physical slots and tests
                // whether the tracked card was the earlier printed one.
                Wide a=bit(p.where[w[t]]);
                for(int j=0;j<t;j++){
                    Wide next=0;
                    for(Wide u=a;u;u&=u-1){
                        int slot=first(u);
                        for(int k=0;k<K;k++){
                            Wide m=options[h][j][k]&(w[t]==w[j]?bit(slot):~bit(slot));
                            for(;m;m&=m-1){
                                int r=first(m),x=p.inv[slot],l=lefts[r],y=partner(r,k);
                                if(x==l||x==y) x^=l^y;
                                next|=bit(x);
                            }
                        }
                    }
                    a=next;
                }
                assert(a==rset);
                Wide available=rset&allowed[h][t]&~ban,R=0,land=0;
                auto moves=options[h][t];
                fill(moves,moves+K,0);
                for(Wide v=available;v;v&=v-1){
                    int r=first(v);
                    int left=lefts[r];
                    for(int k=0;k<K;k++){
                        int right=partner(r,k);
                        int z=p.inv[r];
                        if(z==left||z==right) z^=left^right;
                        bool ok=!((must|bit(r))&bit(z));
                        int alt=find(p.s,p.s+n,r)-p.s;
                        int dest=alt==right?left:alt==left?right:alt;
                        assert(dest==z && ok==(r!=dest && !(must&bit(dest))));
                        if(ok){moves[k]|=bit(r);R|=bit(r);land|=bit(z);}
                    }
                }
                if(truth) assert(R&bit(truth[h*p.L+t]));
                if(!R) return passes;
                if(R!=allowed[h][t]){allowed[h][t]=R;again=true;}
                if(single(R) && !(must&R)){must|=R;again=true;}
                if(single(land) && !(ban&land)){ban|=land;again=true;}
                if(must&ban) return passes;
                if(t+1==p.L) continue;
                // Gather in coordinates back[t+1]. Only the selected
                // reader can hold g. Keep the union across all choices.
                Wide out[N];
                if(single(R)){
                    int r=first(R);
                    state[p.back[t][r]]=g;
                    for(Wide u=rset^R;u;u&=u-1) state[p.back[t][first(u)]]&=~g;
                    int z=p.back[t+1][lefts[r]];
                    Wide keep=0;
                    for(int k=0;k<K;k++) if(moves[k]){
                        int y=p.back[t+1][partner(r,k)];
                        keep|=state[y];
                    }
                    for(int k=1;k<K;k++) if(moves[k]){
                        int y=p.back[t+1][partner(r,k)];
                        if(land && K>1){
                            bool another=false;
                            for(int l=0;l<K;l++) if(l!=k && moves[l]) another=true;
                            state[y]=(another?state[y]:0)|state[z];
                        }
                    }
                    state[z]=keep;
                }else{
                    fill(out,out+n,0);
                    for(int k=0;k<K;k++) for(Wide m=moves[k];m;m&=m-1){
                        int r=first(m),x=lefts[r],y=partner(r,k);
                        for(int j=0;j<n;j++){
                            int i=p.back[t+1][j];
                            int dest=p.back[t+1][j==x?y:j==y?x:j];
                            out[dest]|=i==p.back[t][r]?g:state[i]&~g;
                        }
                    }
                    copy(out,out+n,state);
                }
            }
        }
        return 0;
    }
};
}
extern "C" int multi(int n,int H,int L,const Byte*b,const Byte*s,const Byte*q,const Byte*w,
                     int k,int *summary,int *open,int cap,const Byte *known,const Byte *steps){
    Input p(n,H,L,b,s,q,w);
    if(known){
        Wide subset=0;
        for(int i=0;i<k;i++) subset|=bit(steps[i]);
        for(Wide clause:p.need) assert(clause&subset);
        assert(!Bound(p,subset).quick());
        assert(!Bound(p,subset).test(known));
        return 1;
    }
    int unresolved=0;
    auto test=[&](Wide subset){
        for(Wide clause:p.need) if(!(clause&subset)){summary[0]++;return;}
        Bound z(p,subset);
        // A null residual buffer on an enumeration reproduces the unaccelerated pilot.
        if(open && z.quick()){summary[13]++;return;}
        int r=z.test();
        if(r) summary[r]++;
        else {
            if(open && unresolved<cap){
                int j=unresolved*k;
                for(Wide m=subset;m;m&=m-1) open[j++]=first(m);
            }
            unresolved++;
        }
    };
    for(int a=1;a<n;a++) for(int c=a+1;c<n;c++) for(int d=c+1;d<n;d++){
        Wide m=bit(a)|bit(c)|bit(d);
        if(k==3) test(m);
        else for(int e=d+1;e<n;e++) test(m|bit(e));
    }
    return unresolved;
}
