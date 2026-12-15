// Anonymous compatibility only. Pair propagation follows W795 fast.cpp/digits.cpp.
// In the second search each (clock, prime) has an explicit set of possible residues.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Events=vector<array<int,3>>;
struct Cap{};
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
double deadline;
void checkcap(){if(cpu()>=deadline)throw Cap{};}
int witness[83];
#include "../W795/edge.hpp"
using Bits=byedge::U;
using Domain=byedge::State;
using byedge::pop;
int ix(Bits x){assert(x);return byedge::bit(x);}
Bits one(int x){return Bits(1)<<x;}

// An optional relaxation. For each size, bits by ordinal encode which
// copies require parity 1. A negative mask disconnects that size.
struct Parity {
    int bitset[11];
    // With one positive exception index also keep all original gcd
    // tests among other sizes. This mode is used only on FI sizes.
    int exception()const{return bitset[0];}
    int digit(int m,int j)const{return bitset[m]<0 ? -1 : (bitset[m]>>j)&1;}
};
struct Problem{
    bool relaxed;
    Parity parity;
    int n,k,T,mode;
    vector<int> book;
    Events events;
    long long nodes=0;
    int depth=0,conflict=-1,neighbor=-1;
    double start,limit;
    double elapsed(){return cpu()-start;}
    void enter(int level){
        if((++nodes&255)==0)checkcap();
        depth=max(depth,level);
    }
    bool fail(int g,int h){
        if(conflict<0){conflict=g;neighbor=h;}
        return false;
    }
    bool done(const Domain& d){
        for(int g=0;g<k;g++)witness[g]=ix(d[g]);
        return true;
    }
};
bool prefer;
#include "../W795/guide.hpp"

#include "slices.hpp"
#ifdef PROOF
vector<int> tree;
#endif
struct Pairs{
    Problem& p;
    Guide guide;
    byedge::Graph graph;
    struct Arc{int h;Domain ok;};
    vector<Arc> adj[83];
    int freq[83]{};
    Pairs(Problem& ref):p(ref),graph(p.k,p.events){}
    bool solve(Domain d){
        int m[82][82],o[82][82],n=p.n;
        Bits allowed[82][11][11]={};
        // Backwards count from each endpoint, tabulate supports against all constraints.
        for(int b=0;b<n;b++){
            int r=count(p.book.begin(),p.book.end(),p.book[b]),j=0;
            assert(r<=10);
            for(int y=0;y<n;y++){
                int a=(b+n-y)%n;
                if(y && p.book[a]==p.book[b])j++;
                m[y][a]=r;o[y][a]=j;
                for(int s=1;s<=10;s++){
                    if(p.relaxed){
                        int v=p.parity.digit(r,j);
                        for(int i=0;i<s;i++){
                            int w=p.parity.digit(s,i);
                            int x=p.parity.exception();
                            if(x>0 && r!=x && s!=x && (i-j)%gcd(r,s))continue;
                            if((r!=s || i==j) && (v<0 || w<0 || v==w))allowed[y][s][i]|=one(a);
                        }
                        continue;
                    }
                    int h=gcd(r,s);
                    for(int i=j%h;i<s;i+=h)allowed[y][s][i]|=one(a);
                }
            }
        }
        for(int g:graph.order){
            for(auto [y,z]:graph.single[g]){
                for(Bits b=d[g];b;b&=b-1){
                    int a=ix(b);
                    if(!(allowed[z][m[y][a]][o[y][a]]&one(a)))d[g]^=one(a);
                }
                if(!d[g])return p.fail(g,g);
            }
        }
        for(int g=0;g<p.k;g++)for(auto& e:graph.adj[g]){
            freq[g]+=e.links.size();
            adj[g].emplace_back();
            auto& arc=adj[g].back();arc.h=e.h;
            bool active=false;
            for(Bits b=d[g];b;b&=b-1){
                int a=ix(b); Bits v=d[e.h];
                for(auto [y,z]:e.links)v&=allowed[z][m[y][a]][o[y][a]];
                arc.ok[a]=v;
                active|=v!=d[e.h];
            }
            if(!active)adj[g].pop_back();
        }
        if(p.mode==3)return Dense(p).solve(d,adj,freq);
        if(p.mode)guide.init(p,d,m,o);
        return search(d,one(p.k)-1,0);
    }
    bool search(Domain& d,Bits todo,int level){
        p.enter(level);
#ifdef PROOF
        size_t mark=tree.size();tree.push_back(-1);
#endif
        while(todo){
            int g=ix(todo);todo&=todo-1;
            for(auto& e:adj[g]){
                Bits v=0,old=d[e.h];
                for(Bits b=d[g];b;b&=b-1){
                    v|=e.ok[ix(b)];
                    if((v&old)==old)break;
                }
                if(!(v&old))return p.fail(g,e.h);
                if((v&old)!=old){
                    d[e.h]=v&old;
                    if(!p.relaxed || level==0 || pop(d[e.h])<=5)todo|=one(e.h);
                }
            }
        }
        int g=-1,r=100,priority=0;
        for(int i=0;i<p.k;i++){
            int u=pop(d[i]);if(u<=1)continue;
            int rank=level<40?guide.first(i,d[i]):0;
            if(rank>priority || (rank==priority && (u<r || (u==r && freq[i]>freq[g])))){
                r=u;g=i;priority=rank;
            }
        }
        if(g<0)return p.done(d);
#ifdef PROOF
        tree[mark]=g;
#endif
        pair<int,int> order[82];int used=0;
        for(Bits b=d[g];b;b&=b-1){
            int a=ix(b),loss=guide.loss(g,a);
            for(auto& e:adj[g]){
                Bits old=d[e.h],gone=old&~e.ok[a];
                if(gone)loss+=100*pop(gone)/pop(old);
            }
            order[used++]={loss,a};
        }
#ifndef PROOF
        sort(order,order+used);
#endif
        for(int j=0;j<used;j++){
            Domain child=d;
            child[g]=one(order[j].second);
            if(search(child,one(g),level+1))return true;
        }
        return false;
    }
};

struct Powers{
    Problem& p;
    // Bits for each allowed residue, concatenated. Each slice must remain nonempty.
    using Mask=uint64_t;
    using Tape=array<Mask,160>;
    struct Cell{
        int g,t;
        Mask possible[82];
        Bits turns[64]{};
    };
    vector<Cell> cells;
    vector<int> rows[83],clocks[160];
    vector<Mask> slices;
    Mask full=0;
    int degree[83]{};
    Powers(Problem& ref):p(ref){}
    bool valid(Mask r){
        for(Mask slice:slices)if(!(slice&r))return false;
        return true;
    }
    bool solve(Domain d){
        int n=p.n;
        vector<int> sizes(n);
        for(int x:p.book)sizes[x]++;
        vector<int> powers;
        int base[11]={};
        if(p.relaxed){
            slices.push_back(3);full=3;
            if(p.parity.exception()>0){
                // Bit ranges [2,5) and [5,10) are independent digits mod 3 and 5.
                // FI multiplicities have no other shared powers except parity.
                for(int m:sizes)assert(m<=6 || m==10);
                slices.push_back(7<<2);slices.push_back(31<<5);
                full=(1<<10)-1;
            }
            for(int m:sizes)if(m>1 && !base[m]){
                assert(m<=10);
                base[m]=__builtin_popcountll(full);
                assert(base[m]+m<64);
                slices.push_back(((Mask(1)<<m)-1)<<base[m]);
                full|=slices.back();
            }
        }else for(int prime:{2,3,5,7}){
            int q=1;
            for(int m:sizes)if(m){
                assert(m<=10);
                while(m%(q*prime)==0)q*=prime;
            }
            if(q>1){
                powers.push_back(q);
                int pos=__builtin_popcount(full);
                assert(pos+q<32);
                slices.push_back(((1u<<q)-1)<<pos);
                full|=slices.back();
            }
        }
        Mask table[82][82];
        int mult[82][82],ord[82][82];
        for(int a=0;a<n;a++){
            vector<vector<int>> list(n);
            for(int y=0;y<n;y++)list[p.book[(a+y)%n]].push_back(y);
            for(auto& v:list)for(int j=0;j<int(v.size());j++){
                int m=v.size(),y=v[j];Mask r=0;
                mult[y][a]=m;ord[y][a]=j;
                if(p.relaxed){
                    r=full;
                    if(m>1){
                        r&=~(((Mask(1)<<m)-1)<<base[m]);
                        r|=Mask(1)<<(base[m]+j);
                    }
                    int digit=p.parity.digit(m,j);
                    if(digit>=0)r^=1u<<(1-digit);
                    int x=p.parity.exception();
                    if(x>0 && x!=m){
                        if(m%3==0)r=(r&~Mask(7<<2))|(1u<<(2+j%3));
                        if(m%5==0)r=(r&~Mask(31<<5))|(1u<<(5+j%5));
                    }
                }
                int pos=0;
                for(int q:powers){
                    int factor=q;
                    int prime=(q%2==0?2:q%3==0?3:q);
                    while(m%factor)factor/=prime;
                    for(int i=0;i<q;i++,pos++)if(i%factor==j%factor)r|=1u<<pos;
                }
                table[y][a]=r;
            }
        }
        int at[83][160];for(auto& line:at)fill(line,line+160,-1);
        cells.reserve(p.events.size());
        for(auto [g,y,t]:p.events){
            degree[g]++;
            int& idx=at[g][t];
            if(idx<0){
                idx=cells.size();rows[g].push_back(idx);clocks[t].push_back(idx);
                cells.emplace_back();auto& c=cells.back();
                c.g=g;c.t=t;
                fill(c.possible,c.possible+n,full);
            }
            auto& c=cells[idx];
            for(int a=0;a<n;a++)c.possible[a]&=table[y][a];
        }
        for(auto& c:cells){
            for(Bits b=d[c.g];b;b&=b-1){
                int a=ix(b);Mask r=c.possible[a];
                if(!valid(r)){d[c.g]^=one(a);continue;}
                for(;r;r&=r-1)c.turns[__builtin_ctzll(r)]|=one(a);
            }
            if(!d[c.g])return p.fail(c.g,c.g);
        }
        if(p.mode==3){
            assert(p.relaxed);
            Tape t;t.fill(full);
            return bind(d,t,one(p.k)-1,0);
        }
        if(p.mode)guide.init(p,d,mult,ord);
        Tape tape;tape.fill(full);
        return search(d,tape,one(p.k)-1,0);
    }
    // Parity slices are unrestricted or singletons after any fixed turn.
    // Bind only explicit clock values imposed by a chosen turn.
    int losses[83]{};
    bool bind(Domain& d,Tape& tape,Bits todo,int level){
        p.enter(level);
        if(!todo)return p.done(d);
        int g=-1,cost=0,w=1;
        for(Bits b=todo;b;b&=b-1){
            int i=ix(b),u=pop(d[i]),v=2+degree[i]+min(18,losses[i]/32);
            if(g<0 || u*w<cost*v){g=i;cost=u;w=v;}
            if(u==1){g=i;break;}
        }
        for(Bits b=d[g];b;){
            int a=b>>64?127-__builtin_clzll(b>>64):63-__builtin_clzll(b);
            b^=one(a);
            Tape next=tape;
            Domain rem=d;rem[g]=one(a);
            bool ok=true;
            for(int idx:rows[g]){
                auto& c=cells[idx];
                Mask r=c.possible[a],changed=next[c.t]&~r;
                if(!changed)continue;
                next[c.t]&=r;
                for(Mask s:slices)if(changed&s){
                    Mask forced=next[c.t]&s;
                    if(!forced){ok=false;break;}
                    assert(!(forced&(forced-1)));
                    int bit=__builtin_ctzll(forced);
                    for(int j:clocks[c.t]){
                        auto& other=cells[j];int h=other.g;
                        if(!(rem[h]&=other.turns[bit])){
                            p.fail(h,c.t);losses[h]++;ok=false;break;
                        }
                    }
                    if(!ok)break;
                }
                if(!ok)break;
            }
            if(ok && bind(rem,next,todo^one(g),level+1))return true;
        }
        return false;
    }
    Guide guide;
    bool search(Domain& d,Tape& tape,Bits todo,int level){
        p.enter(level);
        while(todo){
            int g=ix(todo);todo&=todo-1;
            for(int idx:rows[g]){
                auto& c=cells[idx];
                Mask r=0,old=tape[c.t];
                for(Bits b=d[g];b;b&=b-1){
                    r|=c.possible[ix(b)];
                    if((r&old)==old)break;
                }
                r&=old;
                if(r==old)continue;
                if(!valid(r))return p.fail(g,c.t);
                tape[c.t]=r;
                for(Mask slice:slices)if((old^r)&slice){
                    for(int j:clocks[c.t]){
                        auto& neighbor=cells[j];int h=neighbor.g;
                        Bits v=0;
                        for(Mask u=r&slice;u;u&=u-1)v|=neighbor.turns[__builtin_ctzll(u)];
                        if(!(v&d[h]))return p.fail(h,c.t);
                        if((d[h]&v)!=d[h]){
                            d[h]&=v;todo|=one(h);
                        }
                    }
                }
            }
        }
        int g=-1,cost=0,w=1,priority=0;
        for(int i=p.k-1;i>=0;i--){
            int u=pop(d[i]);if(u<=1)continue;
            int v=6+degree[i],rank=level<40?guide.first(i,d[i]):0;
            if(rank>priority || (rank==priority && (g<0 || u*w<cost*v))){
                g=i;cost=u;w=v;priority=rank;
            }
        }
        if(g<0)return p.done(d);
        pair<int,int> order[82];int count=0;
        for(Bits b=d[g];b;b&=b-1){
            int a=ix(b);order[count++]={guide.loss(g,a),-a};
        }
        sort(order,order+count);
        for(int i=0;i<count;i++){
            Domain child=d;Tape t=tape;
            child[g]=one(-order[i].second);
            if(search(child,t,one(g),level+1))return true;
        }
        return false;
    }
};

int main(int argc,char** argv){
    assert(argc==2 || argc==3);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string route=argv[1];assert(route=="pairs" || route=="powers");
    Problem p;int length,pin;
    p.relaxed=argc==3;
    if(p.relaxed)assert(string(argv[2])=="parity");
    while(cin>>p.n>>p.k>>p.T>>length>>pin>>p.mode>>p.limit){
        p.start=cpu();deadline=p.start+p.limit;
        assert(0<p.n && p.n<=82 && p.k<=83 && p.T<=160);
        p.nodes=p.depth=0;p.conflict=p.neighbor=-1;
        p.book.resize(p.n);for(auto& x:p.book)cin>>x;
        p.events.resize(length);
        for(auto& e:p.events)cin>>e[0]>>e[1]>>e[2];
        if(p.relaxed)for(int& x:p.parity.bitset)cin>>x;
        Domain d;d.fill(one(p.n)-1);
        if(pin)for(int j=0;j<p.k;j++){int a;cin>>a;if(a>=0)d[j]=one(a);}
        prefer=p.mode==2;
        string status;
        try{
            bool ok=route=="pairs"?Pairs(p).solve(d):Powers(p).solve(d);
            status=ok?"yes":"no";
        }catch(Cap&){status="cap";}
        cout<<status<<" "<<p.nodes<<" "<<p.depth<<" "<<p.conflict<<" "<<p.neighbor<<" "<<p.elapsed();
        if(status=="yes")for(int j=0;j<p.k;j++)cout<<" "<<witness[j];
#ifdef PROOF
        assert(route=="pairs" && !p.relaxed && p.mode==0 && !pin && status=="no");
        if(tree.empty())tree.push_back(-1);
        for(int g:tree)cout<<" "<<g;
        tree.clear();
#endif
        cout<<endl;
    }
}
