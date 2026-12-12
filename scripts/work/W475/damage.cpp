// Build inside generated/work_W475. One input packet per panel/direction.
// Word offsets use cumulative slack. No label key is scored or produced.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using Bits = unsigned __int128;
int pop(Bits x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int low(Bits x) {return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int high(Bits x) {return (x>>64)?127-__builtin_clzll(x>>64):63-__builtin_clzll(x);}
struct Block {
    int pos, len;
    bool left;
    string s;
};
struct Solver {
    vector<int> y;
    vector<Block> w;
    int n, slack;
    Bits ok[22][22][128];
    array<Bits,22> initial{};
    array<int,22> at{};
    long long nodes = 0;
    int method;
    bool feasible = false, forecast = false;
    bool compatible(int i,int p,int j,int q) {
        auto &a=w[i], &b=w[j];
        for(int u=0;u<a.len;u++)
            for(int v=0;v<b.len;v++)
                if(y[a.pos+p+u]==y[b.pos+q+v] && a.s[u]!=b.s[v]) return false;
        return true;
    }
    void prepare() {
        n=w.size();
        slack=int(y.size())-w.back().pos-w.back().len;
        assert(slack<128);
        at.fill(-1);
        for(int i=0;i<n;i++) {
            initial[i]=0;
            for(int p=0;p<=slack;p++)
                if(compatible(i,p,i,p)) initial[i]|=Bits(1)<<p;
        }
        // In the second traversal construct forbidden pairs from the
        // repeated sites in the panel, instead of comparing placed blocks.
        for(int i=0;i<n;i++) for(int j=0;j<i;j++) {
            for(int p=0;p<=slack;p++) {
                ok[i][j][p]=ok[j][i][p]=0;
                for(int q=0;q<=p;q++) if(method || compatible(i,p,j,q)) {
                    ok[i][j][p]|=Bits(1)<<q;
                    ok[j][i][q]|=Bits(1)<<p;
                }
            }
        }
        if(method) {
            vector<vector<pair<int,int>>> cover(y.size());
            for(int i=0;i<n;i++) for(int t=0;t<w[i].len;t++)
                for(int p=0;p<=slack;p++) cover[w[i].pos+p+t].push_back({i,t});
            for(int b=1;b<int(y.size());b++) for(int a=0;a<b;a++) if(y[a]==y[b])
                for(auto [i,u]:cover[b]) for(auto [j,v]:cover[a])
                    if(i>j && w[i].s[u]!=w[j].s[v]) {
                        int p=b-w[i].pos-u,q=a-w[j].pos-v;
                        ok[i][j][p]&=~(Bits(1)<<q);
                        ok[j][i][q]&=~(Bits(1)<<p);
                    }
        }
    }
    void witness() {
        array<char,125> letter{};
        array<bool,125> bound{};
        int end=0,credit=0;
        for(int i=0;i<n;i++) {
            int p=w[i].pos+at[i];
            assert(p>=end && p+w[i].len<=int(y.size()));
            for(char c:w[i].s) {
                int g=y.at(p++);
                assert(!letter.at(g) || letter[g]==c);
                letter[g]=c;
                if(w[i].left) bound[g]=true;
                else credit+=bound[g];
            }
            end=p;
        }
        feasible=true;
        forecast=credit>=8;
    }
    void visit(array<Bits,22> d, unsigned todo) {
        nodes++;
        if(!todo) {witness();return;}
        int best=1000000,i=-1;
        for(unsigned t=todo;t;t&=t-1) {
            int j=__builtin_ctz(t);
            if(!d[j]) return;
            int rank=method? -100*w[j].len+pop(d[j])-j
                           : 100*pop(d[j])-w[j].len;
            if(rank<best) best=rank,i=j;
        }
        todo^=1u<<i;
        for(Bits m=d[i];m && !forecast;) {
            int p=method?high(m):low(m);
            m^=Bits(1)<<p;
            auto next=d;
            bool keep=true;
            for(unsigned t=todo;t;t&=t-1) {
                int j=__builtin_ctz(t);
                if(!(next[j]&=ok[i][j][p])) {keep=false;break;}
            }
            if(keep) {
                at[i]=p;
                visit(next,todo);
            }
        }
    }
};
int main(int argc,char **argv) {
    assert(argc==2);
    static Solver engine;
    auto &s=engine;
    s.method=stoi(argv[1]);
    int id,cut,n,m;
    while(cin>>id>>cut>>n>>m) {
        s.y.resize(m);
        for(auto &g:s.y) cin>>g;
        s.w.clear();
        int pos=0;
        for(int i=0;i<n;i++) {
            string word;
            cin>>word;
            s.w.push_back({pos,int(word.size()),i<cut,word});
            pos+=int(word.size());
        }
        s.nodes=0;
        s.feasible=s.forecast=false;
        s.prepare();
        s.visit(s.initial,(1u<<n)-1);
        cout<<id<<" "<<s.feasible<<" "<<s.forecast<<" "<<s.nodes<<"\n";
    }
}
