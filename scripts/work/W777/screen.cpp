// Two exhaustive traversals of every cell of every null draw. Binary input from run.py.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using u8 = unsigned char;
using i64 = int64_t;
constexpr int N=83, T=48, K=20;
constexpr i64 P=2147483647, M=16807, START=234899046;
using Perm = array<u8,N>;
using Menu = array<Perm,10>;
using Panel = array<u8,51>;
using Rows = array<Panel,9>;

template <typename X> void read_exact(X& x) {
    if (fread(&x, sizeof(x), 1, stdin)!=1) abort();
}
Perm identity(){
    Perm p; iota(p.begin(),p.end(),0); return p;
}
Perm inverse(const Perm& p){
    Perm q;
    for(int i=0;i<N;i++) q[p[i]]=i;
    return q;
}
i64 power(int n){
    i64 a=M,s=1;
    for(;n;n>>=1,a=a*a%P) if(n&1) s=s*a%P;
    return s;
}
constexpr int B_ID[5]={0,1,1,0,1};
constexpr int OFF[5]={9,82,83,-82,-82};
Menu make_menu(i64 root){
    Menu menu;
    static const i64 factor[]={power(9),power(82),power(83),power(P-1-82)};
    for(int j=0;j<4;j++){
        auto& S=menu[2*j];
        S=identity();
        i64 s=root*factor[j]%P;
        for(int i=82;i>0;i--){
            s=s*M%P;
            swap(S[i],S[(i*s+P/2)/P]);
        }
        if(j==3) assert(s==root);
        menu[2*j+1]=inverse(S);
    }
    menu[8]=menu[6]; menu[9]=menu[7];
    return menu;
}
// Separate sampler: explicit draw powers, nearest integer, then undo swaps in reverse.
Menu replay_menu(i64 root){
    Menu menu;
    static const auto factors=[](){
        array<array<i64,83>,5> mat{};
        for(int j=0;j<5;j++) for(int i=82;i>0;i--){
            int d=OFF[j]+83-i;
            mat[j][i]=power(d<0?d+P-1:d);
        }
        return mat;
    }();
    for(int j=0;j<5;j++){
        auto& r=menu[2*j+1];
        r=identity();
        for(int i=1;i<=82;i++){
            i64 s=root*factors[j][i]%P;
            i64 q=s*i/P;
            q+=(2*(s*i-P*q)>P);
            swap(r[i],r[q]);
        }
        for(int i=0;i<N;i++) menu[2*j][r[i]]=i;
    }
    return menu;
}

struct Prefix {
    int len[T]{};
    u8 g[T][9]{};
    int n=0,den=0;
    Prefix(const Rows& rows,int f) {
        set<vector<u8>> seen;
        for(auto& row:rows) {
            vector<u8> seq;
            for(int t=0;t<T;t++){
                seq.push_back(row[t+f]);
                if(seen.insert(seq).second) g[t][len[t]++]=row[t+f];
            }
        }
        for(int k:len) {den+=k*n;n+=k;}
    }
};
struct Archive {
    array<Perm,T> freq{};
    int den=0;
    Archive(const Rows& rows,int f) {
        array<int,9> id{};
        for(int t=0;t<T;t++){
            map<pair<int,int>,int> nodes;
            for(int i=0;i<9;i++){
                u8 g=rows[i][t+f];
                auto e=nodes.emplace(make_pair(id[i],g),int(nodes.size()));
                id[i]=e.first->second;
                if(e.second) freq[t][g]++;
            }
            for(int u=0;u<t;u++)
                den+=nodes.size()*accumulate(freq[u].begin(),freq[u].end(),0);
        }
    }
};
struct Tables {
    array<Perm,T> invpow, deck;
    void init(const Perm& S,const Perm& shadow,const Perm& B){
        Perm R=inverse(S);
        invpow[0]=identity(); deck[0]=B;
        for(int t=1;t<T;t++){
            for(int i=0;i<N;i++) invpow[t][i]=invpow[t-1][R[i]];
            for(int i=0;i<N;i++) deck[t][i]=deck[t-1][shadow[i]];
        }
    }
    int fast(const Prefix& obs,const Perm& pos) const {
        int n=0;
        int hist[N]{};
        u8 buf[9];
        for(int t=0;t<T;t++){
            for(int j=0;j<obs.len[t];j++){
                u8 r=invpow[t][pos[obs.g[t][j]]];
                buf[j]=r;n+=hist[r];
            }
            for(int j=0;j<obs.len[t];j++) hist[buf[j]]++;
        }
        return n;
    }
    int physical(const Archive& obs,const Perm& undo) const {
        // Count all same-slot pairs, subtract tied-clock pairs in that slot.
        int pairs=0;
        int total[N]{};
        for(int t=0;t<T;t++){
            auto& at=obs.freq[t];
            for(int j=0;j<N;j++){
                int k=at[undo[deck[t][j]]];
                total[j]+=k;
                pairs-=k*(k-1);
            }
        }
        for(int k:total) pairs+=k*(k-1);
        assert(pairs%2==0);
        return pairs/2;
    }
};
struct Frac {
    int a=0,b=1;
    bool operator<(const Frac& o) const {return i64(a)*o.b<i64(b)*o.a;}
    double value() const {return double(a)/b;}
};
using Scores=array<Frac,K>;
struct Scanner {
    array<Perm,2> bases,slots;
    array<Prefix,2> pref;
    array<Archive,2> arcs;
    array<Tables,10> tab;
    Scanner(const Rows& rows,const array<Perm,2>& B):
            bases(B),slots{inverse(B[0]),inverse(B[1])},
            pref{Prefix(rows,1),Prefix(rows,3)},arcs{Archive(rows,1),Archive(rows,3)}{
        for(int i=0;i<2;i++) assert(pref[i].den==arcs[i].den && arcs[i].den>0);
    }
    void init(i64 root){
        Menu Q=make_menu(root),other=replay_menu(root);
        assert(Q==other);
        for(int i=0;i<10;i++) tab[i].init(Q[i],other[i],bases[B_ID[i/2]]);
    }
    Scores score(const Perm& labels) const {
        Perm undo=inverse(labels);
        Perm pos[2];
        for(int b:{0,1}) for(int g=0;g<N;g++) pos[b][g]=slots[b][labels[g]];
        Scores a;
        for(int i=0;i<10;i++) for(int f:{0,1}){
            int x=tab[i].fast(pref[f],pos[B_ID[i/2]]);
            int y=tab[i].physical(arcs[f],undo);
            assert(x==y);
            a[2*i+f]={x,pref[f].den};
        }
        return a;
    }
};
struct Null {
    int marginal[K]{}, corrected[K]{};
    int ge=0,eq=0;
    vector<Frac> maxima;
    void add(const Scores& target,const Scores& draw){
        auto v=*max_element(draw.begin(),draw.end());
        auto ref=*max_element(target.begin(),target.end());
        ge+=!(v<ref); eq+=!(v<ref)&&!(ref<v);
        for(int i=0;i<K;i++){
            marginal[i]+=!(draw[i]<target[i]);
            corrected[i]+=!(v<target[i]);
        }
        maxima.push_back(v);
    }
    void print(){
        sort(maxima.begin(),maxima.end());
        cout<<"["<<ge<<","<<eq;
        for(double q:{0.,.5,.9,.95,.99,1.}) cout<<","<<maxima[size_t(q*(maxima.size()-1))].value();
        cout<<"]";
    }
};
int main(){
    cout.precision(12);
    Menu check;read_exact(check);
    assert(check==make_menu(START));
    const set<int> fixed={50,80,36,76,63,34,27,77,33,66,5};
    uint32_t m=0;
    while(fread(&m,sizeof(m),1,stdin)==1){
        assert(m>0 && m<=100000);
        Rows rows; array<Perm,2> B;
        read_exact(rows);read_exact(B);
        Scanner sc(rows,B);
        sc.init(START);
        Scores obs=sc.score(identity());
        Null L,R;
        for(unsigned i=0;i<m;i++){
            Perm pi; read_exact(pi);
            for(int g:fixed) assert(pi[g]==g);
            Perm test=pi;sort(test.begin(),test.end());assert(test==identity());
            L.add(obs,sc.score(pi));
        }
        for(unsigned i=0;i<m;i++){
            uint32_t root; read_exact(root); assert(root>=1&&root<P);
            sc.init(root);
            R.add(obs,sc.score(identity()));
        }
        cout<<"{\"n\":["<<sc.pref[0].n<<","<<sc.pref[1].n<<"],\"L\":";
        L.print();cout<<",\"R\":";R.print();cout<<",\"cells\":[";
        for(int i=0;i<K;i++){
            int rank=1;
            for(auto& x:obs) rank+=obs[i]<x;
            if(i)cout<<",";
            cout<<"["<<obs[i].a<<","<<obs[i].b<<","<<rank<<","<<L.marginal[i]<<","<<L.corrected[i]
                <<","<<R.marginal[i]<<","<<R.corrected[i]<<"]";
        }
        cout<<"]}"<<endl;
    }
    return 0;
}
