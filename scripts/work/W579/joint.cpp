// Scan source starts. First filter by single-span previous distances, then intersect
// necessary diagonal relations as bit sets. Cross relations decide every edge.
// Three compatible legs form a triangle because all constraints are pairwise.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;

using Row = vector<int>;
int N,T,M;
vector<Row> readrows(int n) {
    vector<Row> v(n);
    for(auto &r:v) {
        int l; cin>>l; r.resize(l);
        for(int &x:r) cin>>x;
        assert(cin);
    }
    return v;
}
struct Leg { int i,t; };
Leg site[1050];
int num;
struct Best {
    int m=0,i=0,j=0,a=-1,b=-1,c=-1;
    long long count=0;
    void see(int n,int x,int y,int u,int v,int w=-1) {
        if(n<m) return;
        if(n>m) {
            m=n; i=x; j=y; a=u; b=v; c=w; count=0;
        }
        count++;
    }
    void dump() const {
        cout<<m<<" "<<count<<" "<<i<<" "<<j;
        for(int p:{a,b,c}) if(p>=0) cout<<" "<<site[p].i<<" "<<site[p].t;
        cout<<"\n";
    }
};
using Mask = uint64_t;
constexpr int D=5,H=17;
Mask ww[D][83][H], ss[D][30][83][H];
int lcp[1050];
long long prevS[83],stamp=0;
uint8_t edges[1050][1050];
vector<Row> wire,deck,book;
unsigned short accept[136][136][136];
int id[9][136];
Best result[2][2][2]; // shared, distinct offsets, triple

int cross(int p,int q,const int* text,int threshold) {
    auto [i,a]=site[p];
    auto [j,b]=site[q];
    int n=min(lcp[p],lcp[q]);
    // Test all cross-span equality comparisons by increasing square.
    for(int h=0;h<n;h++) {
        int c=wire[i][a+h], d=deck[a+h][text[h]];
        int e=wire[j][b+h], f=deck[b+h][text[h]];
        if((c==e)!=(d==f)) return h;
        for(int k=0;k<h;k++) {
            if((c==wire[j][b+k])!=(d==deck[b+k][text[k]])) return h;
            if((e==wire[i][a+k])!=(f==deck[a+k][text[k]])) return h;
        }
    }
    return n;
}
bool replay(int a,int b,int c,const int* text,int m) {
    // First-occurrence codes on an interleaving, independent of the square tests.
    int sw[83]={},sl[83]={},ix=0;
    for(int h=0;h<m;h++) {
        for(int z:{a,b,c}) if(z>=0) {
            auto [i,t]=site[z];
            int &v=sw[wire[i][t+h]],&w=sl[deck[t+h][text[h]]];
            ++ix;
            if(!v) v=ix;
            if(!w) w=ix;
            if(v!=w) return false;
        }
    }
    return true;
}
void solve(int i,int j,int floor) {
    int left=book[i].size()-j;
    int lower=135, sep=135;
    for(int d:{0,1}) for(int k:{0,1}) {
        lower=min(lower,result[1][d][k].m);
        sep=min(sep,result[0][d][k].m);
    }
    lower=max(lower,floor); sep=max(sep,floor==1?1:12);
    if(left<min(lower,sep)) return;
    const int* text=book[i].data()+j;
    Mask active[H]={};
    vector<int> plain;
    for(int t=0;t<T;t++) {
        unsigned live=accept[t][0][0];
        int h=0;
        stamp+=T+1;
        for(;live && h<min(left,T-t);h++) {
            long long &u=prevS[deck[t+h][text[h]]];
            unsigned next=live&accept[t][h][max(0LL,u-stamp)];
            u=stamp+h+1;
            if(h>=min(lower,sep))
                for(unsigned drop=live^next;drop;drop&=drop-1) {
                    int z=id[__builtin_ctz(drop)][t];
                    lcp[z]=h;
                    if(h>=lower) active[z/64]|=Mask(1)<<(z%64);
                    if(h>=sep) plain.push_back(z);
                }
            live=next;
        }
        if(h>=min(lower,sep)) for(;live;live&=live-1) {
            int z=id[__builtin_ctz(live)][t];
            lcp[z]=h;
            if(h>=lower) active[z/64]|=Mask(1)<<(z%64);
            if(h>=sep) plain.push_back(z);
        }
    }
    for(int a:plain) for(int b:plain) if(site[a].i<site[b].i) {
        int n=min(lcp[a],lcp[b]);
        result[0][0][0].see(n,i,j,a,b);
        if(site[a].t!=site[b].t) result[0][1][0].see(n,i,j,a,b);
        if(n<min(result[0][0][1].m,result[0][1][1].m)) continue;
        for(int c:plain) if(site[c].i>site[b].i) {
            int m=min(n,lcp[c]);
            result[0][0][1].see(m,i,j,a,b,c);
            if(site[a].t!=site[b].t && site[a].t!=site[c].t && site[b].t!=site[c].t)
                result[0][1][1].see(m,i,j,a,b,c);
        }
    }
    int depth=min(D,lower);
    for(int block=(num-1)/64;block>=0;block--) {
        while(active[block]) {
            int a=block*64+63-__builtin_clzll(active[block]);
            active[block]^=Mask(1)<<(a%64);
            auto [pa,ta]=site[a];
            int neighbors[1050],degree=0;
            if(!pa) continue;
            const Mask* W[D]; const Mask* S[D];
            for(int h=0;h<depth;h++) {
                W[h]=ww[h][wire[pa][ta+h]];
                S[h]=ss[h][text[h]][deck[ta+h][text[h]]];
            }
            for(int k=0;k<=block;k++) {
                Mask cand=active[k];
                for(int h=0;h<depth && cand;h++) cand&=~(W[h][k]^S[h][k]);
                while(cand) {
                    int b=k*64+__builtin_ctzll(cand);
                    cand&=cand-1;
                    if(site[b].i==pa) continue;
                    int m=cross(a,b,text,lower);
                    if(m>=lower) {
                        assert(replay(a,b,-1,text,m));
                        result[1][0][0].see(m,i,j,b,a);
                        if(ta!=site[b].t) result[1][1][0].see(m,i,j,b,a);
                        neighbors[degree++]=b;
                        edges[b][a]=m;
                    }
                }
            }
            // b,c have not yet been processed. Test their remaining relation directly.
            for(int r=0;r<degree;r++) for(int s=0;s<r;s++) {
                int b=neighbors[r],c=neighbors[s];
                if(site[b].i==site[c].i) continue;
                int m=min({int(edges[b][a]),int(edges[c][a]),cross(b,c,text,lower)});
                if(m<lower) continue;
                assert(replay(a,b,c,text,m));
                result[1][0][1].see(m,i,j,c,b,a);
                if(ta!=site[b].t && ta!=site[c].t && site[b].t!=site[c].t)
                    result[1][1][1].see(m,i,j,c,b,a);
            }
        }
    }
}
int main(int argc,char** argv) {
    ios::sync_with_stdio(false);
    int floor=stoi(argv[1]);
    cin>>N>>T>>M;
    wire=readrows(N); deck=readrows(T); book=readrows(M);
    for(int i=0;i<N;i++) for(int t=0;t<(int)wire[i].size();t++) {
        site[num]={i,t}; id[i][t]=num;
        int seen[83]={};
        for(int h=0;t+h<(int)wire[i].size();h++) {
            int c=wire[i][t+h];
            accept[t][h][seen[c]]|=1<<i;
            seen[c]=h+1;
            if(h<D) {
                ww[h][c][num/64]|=Mask(1)<<(num%64);
                for(int x=0;x<30;x++)
                    ss[h][x][deck[t+h][x]][num/64]|=Mask(1)<<(num%64);
            }
        }
        num++;
    }
    for(int i=0;i<M;i++) {
        for(int j=0;j<(int)book[i].size();j++) solve(i,j,floor);
    }
    for(auto &a:result) for(auto &b:a) for(auto &v:b) v.dump();
}
