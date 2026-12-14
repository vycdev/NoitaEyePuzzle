// W694: physical interventions on retained, randomly renamed panels.
// Reads only the explicit packet from power.py. All coordinates here are local.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;

using Wire = array<vector<int>, 9>;
using IDs = array<int, 9>;
using Scores = array<int, 4>;
using Table = array<array<Scores, 83>, 9>;
IDs dealt;
vector<IDs> tuples;
const int tests = 8;
const vector<int> doses{1,2,3,4,5,6,7,8,10,12,16,20,24};
enum Regime { BASE, PARTNER, OWN, MIX, BOTH, LONG_PARTNER, LONG_BOTH, NREG };
const char *names[] = {"base","partner","own","mixed","both","long_partner","long_both"};

struct Fork {
    int a, b, x, y, length;
    bool valid(const Wire& w) const {
        if(w[a][x] == w[b][y]) return false;
        for(int p=1; p<=length; ++p) if(w[a][x-p] != w[b][y-p]) return false;
        return true;
    }
};

// Join all exits following the same digram. Count longer shared suffixes
// only after matching the digram. Distinct indices remain distinct.
vector<Fork> find_forks(const Wire& w) {
    array<int,83*83> head;
    head.fill(-1);
    struct Exit {int panel, index, prev;};
    vector<Exit> chain;
    chain.reserve(900);
    vector<Fork> result;
    result.reserve(64);
    for(int b=0;b<9;b++){
        const auto& v=w[b];
        for(int y=2;y<(int)v.size();y++){
            int code=83*v[y-2]+v[y-1];
            for(int q=head[code];q>=0;q=chain[q].prev){
                int a=chain[q].panel, x=chain[q].index;
                if(a==b || w[a][x]==v[y]) continue;
                int n=2;
                while(x>n && y>n && w[a][x-n-1]==v[y-n-1]) ++n;
                result.push_back({a,b,x,y,n});
            }
            chain.push_back({b,y,head[code]});
            head[code]=int(chain.size())-1;
        }
    }
    return result;
}

// Exact permutation tail. For each mask of r used labels count completions
// of the first r panels by score, saturating at the observed score.
int order_ge(const Table& weight, int col, int obs) {
    if(!obs) return 362880;
    vector<int> dp(512*(obs+1));
    int high[512]={};
    dp[0]=1;
    for(int mask=0;mask<511;mask++){
        const int* src=&dp[mask*(obs+1)];
        int row=__builtin_popcount(mask);
        for(int free_bits=511^mask;free_bits;free_bits &= free_bits-1){
            int id=__builtin_ctz(free_bits), next=mask|(1<<id);
            int add=weight[row][dealt[id]][col];
            int* dst=&dp[next*(obs+1)];
            int end=high[mask];
            high[next]=max(high[next],min(obs,end+add));
            for(int k=0;k<=end;k++) dst[min(obs,k+add)] += src[k];
        }
    }
    return dp.back();
}

struct Test {
    Scores observed{}, pairs{}, order{}, mc{};
    int nf=0, nlong=0;
    int success=0, both_nulls=0;
    Test(const Wire& w){
        const auto forks=find_forks(w);
        nf=int(forks.size());
        Table weight{};
        bool seen[9][9][4]={};
        for(auto f:forks){
            nlong+=(f.length>=3);
            for(int side=0;side<2;side++){
                int a=side? f.b : f.a, b=side? f.a : f.b, u=w[a][side? f.y : f.x];
                for(int c=0;c<(f.length>=3?4:2);c++){
                    ++weight[b][u][c];
                    if(!(c&1)) ++weight[a][u][c];
                    if(u==dealt[b] || (!(c&1) && u==dealt[a])){
                        observed[c]++;
                        if(!seen[f.a][f.b][c]) { seen[f.a][f.b][c]=true; ++pairs[c]; }
                    }
                }
            }
        }
        array<pair<double,int>, tests> ranked{};
        for(const auto& ids:tuples){
            Scores v{};
            for(int i=0;i<9;i++){
                const auto& r=weight[i][ids[i]];
                for(int c=0;c<4;c++) v[c]+=r[c];
            }
            for(int c=0;c<4;c++) mc[c]+=v[c]>=observed[c];
        }
        for(int c=0;c<4;c++){
            order[c]=order_ge(weight,c,observed[c]);
            assert(order[c]>=1 && order[c]<=362880);
            ranked[c]={order[c]/362880.,c};
            ranked[c+4]={(mc[c]+1)/20000.,c+4};
        }
        sort(ranked.begin(),ranked.end());
        int rej=0;
        for(int k=0;k<8;k++){
            if(ranked[k].first*(8-k)>.01) break;
            rej |= 1<<ranked[k].second;
        }
        both_nulls=rej & (rej>>4);
        for(int c=0;c<4;c++) if((both_nulls & (1<<c)) && pairs[c]>=3) success |= 1<<c;
    }
};

struct Totals {
    int n=0, pass=0, sig=0, low=0;
    int forks=0, longer=0, changed=0, nsites=0;
    Scores hits{}, support{}, by_col{};
    void add(const Test& t, int edits, int sites){
        n++;
        pass+=t.success!=0;
        sig+=t.both_nulls!=0;
        low+=(t.observed[0]<=2 && t.observed[2]==0);
        forks+=t.nf; longer+=t.nlong; changed+=edits; nsites+=sites;
        for(int i=0;i<4;i++){
            hits[i]+=t.observed[i]; support[i]+=t.pairs[i];
            by_col[i]+=(t.success>>i)&1;
        }
    }
};
Totals totals[NREG][25];

void print4(const Scores& arr){
    for(auto x:arr) cout<<' '<<x;
}

struct Rng {
    mt19937_64 rng;
    explicit Rng(uint64_t seed):rng(seed){}
    int draw(uint64_t n){
        uint64_t x;
        do{x=rng();}while(x<(-n)%n);
        return x%n;
    }
    template<class T> void scramble(T& seq){
        for(int i=(int)seq.size()-1;i>0;i--) swap(seq[i],seq[draw(i+1)]);
    }
};

struct Mark { Fork f; int sides; bool own; };

bool legal(const Wire& w, const Mark& m){
    auto f=m.f;
    if(!f.valid(w)) return false;
    for(int s=0;s<2;s++) if(m.sides & (1<<s)){
        int i=s?f.b:f.a, x=s?f.y:f.x;
        const auto& v=w[i];
        if(v[x]!=dealt[m.own?i:(s?f.a:f.b)]) return false;
        if(v[x-1]==v[x] || (x+1<(int)v.size() && v[x]==v[x+1])) return false;
    }
    return true;
}

void evaluate(int rep,int r,const Wire& w,const vector<Mark>& marked,int edits,int sites){
    int d=int(marked.size());
    Test t(w);
    assert(t.observed[0]>=sites);
    if(r==PARTNER || r==LONG_PARTNER || r==BOTH || r==LONG_BOTH) assert(t.observed[1]>=sites);
    if(r==LONG_PARTNER || r==LONG_BOTH) assert(t.observed[3]>=sites);
    totals[r][d].add(t,edits,sites);
    if(rep<3){
        cout<<"A "<<rep<<' '<<names[r]<<' '<<d<<' '<<edits<<' '<<sites<<' '<<t.nf<<' '<<t.nlong<<' '<<t.success;
        print4(t.observed); print4(t.pairs); print4(t.order); print4(t.mc);
        cout<<'\n';
        for(const auto& v:w) {
            for(int x:v) cout<<x<<' ';
            cout<<'\n';
        }
        for(auto mark:marked){
            auto f=mark.f;
            cout<<f.a<<' '<<f.b<<' '<<f.x<<' '<<f.y<<' '<<f.length<<' '<<mark.sides<<' '<<mark.own<<'\n';
        }
    }
}

void experiment(int rep, int r, Wire w, vector<Fork> candidates, Rng& gen){
    gen.scramble(candidates);
    vector<Mark> marks;
    int changes=0, sites=0;
    bool paired=r==BOTH || r==LONG_BOTH;
    bool longer=r==LONG_PARTNER || r==LONG_BOTH;
    Wire touched=w;
    for(auto& row:touched) fill(row.begin(),row.end(),0);
    for(auto f:candidates){
        if(longer && f.length<3) continue;
        int choice=paired ? 3 : (1<<gen.draw(2));
        bool own=r==OWN || (r==MIX && gen.draw(2));
        if((choice&1 && touched[f.a][f.x]) || (choice&2 && touched[f.b][f.y])) continue;
        int& u=w[f.a][f.x]; int& v=w[f.b][f.y];
        int old_u=u, old_v=v;
        if(choice&1) u=dealt[own?f.a:f.b];
        if(choice&2) v=dealt[own?f.b:f.a];
        Mark m{f,choice,own};
        bool accept=legal(w,m);
        for(const auto& mark:marks) accept &= legal(w,mark);
        if(!accept){
            u=old_u; v=old_v;
            continue;
        }
        if(choice&1) touched[f.a][f.x]=1;
        if(choice&2) touched[f.b][f.y]=1;
        sites+=__builtin_popcount(choice);
        changes+=(u!=old_u)+(v!=old_v);
        marks.push_back(m);
        int d=(int)marks.size();
        if(binary_search(doses.begin(),doses.end(),d)) evaluate(rep,r,w,marks,changes,sites);
        if(d==(longer?4:24)) break;
    }
}

int main(int argc, char** argv){
    assert(argc==3);
    int first=stoi(argv[1]), last=stoi(argv[2]);
    for(int& v:dealt) cin>>v;
    Wire original;
    for(auto& panel:original){
        int n; cin>>n;
        panel.resize(n);
        for(int& v:panel) cin>>v;
        assert(adjacent_find(panel.begin(),panel.end())==panel.end());
    }
    tuples.resize(19999);
    for(auto& ids:tuples) for(int& v:ids) cin>>v;
    assert(cin);
    auto candidates=find_forks(original);
    assert(candidates.size()==46);
    for(int rep=first;rep<last;rep++){
        Rng gen(69420261214ULL+rep);
        array<int,83> mapping;
        iota(mapping.begin(),mapping.end(),0);
        gen.scramble(mapping);
        Wire base=original;
        for(auto& v:base) for(int& x:v) x=mapping[x];
        evaluate(rep,BASE,base,{},0,0);
        for(int r=1;r<NREG;r++) experiment(rep,r,base,candidates,gen);
        if((rep-first+1)%256==0) cerr<<"Replicates complete through "<<rep<<"\n";
    }
    for(int r=0;r<NREG;r++){
        for(int d=0;d<=24;d++){
            if(r==BASE ? d!=0 : (!binary_search(doses.begin(),doses.end(),d) || (r>=LONG_PARTNER && d>4))) continue;
            const auto& t=totals[r][d];
            cout<<"T "<<names[r]<<' '<<d<<' '<<t.n<<' '<<t.pass<<' '<<t.sig<<' '<<t.low<<' '
                <<t.forks<<' '<<t.longer<<' '<<t.changed<<' '<<t.nsites;
            print4(t.hits); print4(t.support); print4(t.by_col);
            cout<<'\n';
        }
    }
}
