// Sweep intermediate decks one book at a time. Reuse the rank tables.
// The pair search precomputes all allowed neighboring turns, the prime
// search writes a residue only when its required precision increases.
#include <algorithm>
#include <array>
#include <cmath>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
using Domain=array<Bits,83>;
Bits one(int i){return Bits(1)<<i;}
int ix(Bits x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int pop(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Cap{};
double now(){return double(clock())/CLOCKS_PER_SEC;}
struct Problem{
    int n,k;
#ifdef ORDERING
    int T;
    vector<array<int,3>> events;
    vector<int> book;
    double limit;
    double elapsed(){return now()-deadline+limit;}
#endif
    int a[83];
    int nodes=0;
    double deadline;
    void enter(int){
        if((++nodes&255)==0 && now()>deadline)throw Cap{};
    }
    bool done(const Domain& d){
        for(int i=0;i<k;i++)a[i]=ix(d[i]);
        return true;
    }
    bool fail(int,int){return false;}
};
#ifdef ORDERING
bool prefer=false;
#include "../W795/guide.hpp"
Guide advice;
#endif
#include "slices.hpp"
struct Visit{int g,y,t;};
using Packet=vector<Visit>;
struct Pairs{
    Problem& p;
    Dense dense;
    int id[82][82];
    Bits ok[82][64]{};
    // One id per size and ordinal. Reject exactly differing residues at
    // the common divisor, including the case of identical sizes.
    Pairs(Problem& ref,const vector<int>& book):p(ref),dense(p){
        int n=p.n;
        vector<pair<int,int>> codes;
        for(int m=1;m<=10;m++)for(int j=0;j<m;j++)codes.emplace_back(m,j);
        Bits by[82][64]={};
        for(int b=0;b<n;b++){
            int m=count(book.begin(),book.end(),book[b]),j=0;
            assert(m<=10);
            for(int y=0;y<n;y++){
                int a=(b+n-y)%n;
                if(y && book[b]==book[a])j++;
                int c=m*(m-1)/2+j;
                id[y][a]=c;
                by[y][c]|=one(a);
            }
        }
        for(int i=0;i<55;i++)for(int j=0;j<55;j++){
            auto [m,o]=codes[i];auto [r,v]=codes[j];
            if((o-v)%gcd(m,r)==0)for(int y=0;y<n;y++)ok[y][i]|=by[y][j];
        }
    }
    bool check(const Packet& ev){
        vector<Visit> at[160];
        for(auto& e:ev)at[e.t].push_back(e);
        Domain d;d.fill(one(p.n)-1);
        for(auto& e:ev)for(auto& v:at[e.t])if(v.g==e.g && v.y<e.y){
            for(Bits b=d[e.g];b;b&=b-1){
                int a=ix(b);
                if(!(one(a)&ok[v.y][id[e.y][a]]))d[e.g]^=one(a);
            }
            if(!d[e.g])return false;
        }
        for(int g=0;g<p.k;g++){
            dense.strength[g]=10;dense.failed[g]=0;
            for(Bits b=d[g];b;b&=b-1){
                int a=ix(b);
                auto& row=dense.support[g*p.n+a];
                row=d;row[g]=one(a);
            }
        }
        for(auto& e:ev){
            const auto& others=at[e.t];
            dense.strength[e.g]+=int(others.size())-1;
            for(Bits b=d[e.g];b;b&=b-1){
                int a=ix(b),i=id[e.y][a];
                auto& row=dense.support[e.g*p.n+a];
                for(auto& v:others)if(v.g!=e.g)row[v.g]&=ok[v.y][i];
            }
        }
#ifdef ORDERING
        advice=Guide{};
        int counts[82][82],ord[82][82];
        for(int y=0;y<p.n;y++)for(int a=0;a<p.n;a++){
            int i=id[y][a],m=1;
            while(m*(m+1)/2<=i)m++;
            counts[y][a]=m;ord[y][a]=i-m*(m-1)/2;
        }
        advice.init(p,d,counts,ord);
#endif
        return dense.search(d,one(p.k)-1,0);
    }
};
struct Powers{
    Problem& p;
    struct Req{uint8_t base,power,value;};
    struct List{Req req[2];int count=0;};
    List need[82][82];
    Bits allowed[11][10][82]={};
    vector<Visit> rows[83],clocks[160];
    int fail[83]{};
    using Tape=array<array<uint8_t,4>,160>;
    // Store two 4-bit numbers: largest compulsory power and its residue.
    Powers(Problem& ref,const vector<int>& book):p(ref){
        int primes[]={2,3,5,7},maxpow[4]={};
        for(int a=0;a<p.n;a++){
            vector<vector<int>> pos(p.n);
            for(int y=0;y<p.n;y++)pos[book[(a+y)%p.n]].push_back(y);
            for(auto& v:pos)for(int j=0;j<int(v.size());j++){
                auto& list=need[a][v[j]];
                int m=v.size();assert(m<=10);
                for(int i=0;i<4;i++){
                    int q=1;while(m%(q*primes[i])==0)q*=primes[i];
                    maxpow[i]=max(maxpow[i],q);
                    if(q>1)list.req[list.count++]={uint8_t(i),uint8_t(q),uint8_t(j%q)};
                }
            }
        }
        for(int h=0;h<4;h++)for(int q=primes[h];q<=maxpow[h];q*=primes[h]){
            for(int a=0;a<p.n;a++)for(int y=0;y<p.n;y++){
                auto& l=need[a][y];
                for(int j=0;j<q;j++){
                    bool valid=true;
                    for(int i=0;i<l.count;i++){
                        auto [base,power,value]=l.req[i];
                        if(base==h && (j-value)%min(q,int(power)))valid=false;
                    }
                    if(valid)allowed[q][j][y]|=one(a);
                }
            }
        }
    }
    bool search(const Domain& d,const Tape& tape,Bits todo){
        p.enter(0);
        if(!todo)return p.done(d);
        int g=-1,u=0,w=1;
        for(Bits b=todo;b;b&=b-1){
            int h=ix(b),v=pop(d[h]),strength=2+int(rows[h].size())+min(18,fail[h]/16);
            if(g<0 || v*w<u*strength){g=h;u=v;w=strength;}
            if(v==1){g=h;break;}
        }
#ifdef ORDERING
        int priority=0;
        for(Bits b=todo;b;b&=b-1){
            int h=ix(b),r=advice.first(h,d[h]);
            if(r>priority){g=h;priority=r;}
        }
#endif
        for(Bits b=d[g];b;){
            int a=b>>64?127-__builtin_clzll(b>>64):63-__builtin_clzll(b);
#ifdef ORDERING
            for(Bits q=b;q;q&=q-1)if(advice.loss(g,ix(q))<advice.loss(g,a))a=ix(q);
#endif
            b^=one(a);
            Domain next=d;next[g]=one(a);
            Tape t=tape;
            bool valid=true;
            for(auto& e:rows[g]){
                auto& l=need[a][e.y];
                for(int i=0;i<l.count;i++){
                    auto [base,q,j]=l.req[i];
                    auto& r=t[e.t][base];
                    int last=r>>4;
                    if(last && ((r&15)-j)%min(last,int(q))){valid=false;break;}
                    if(last>=q)continue;
                    r=(q<<4)|j;
                    for(auto& v:clocks[e.t]){
                        if(!(next[v.g]&=allowed[q][j][v.y])){
                            fail[v.g]++;valid=false;break;
                        }
                    }
                    if(!valid)break;
                }
                if(!valid)break;
            }
            if(valid && search(next,t,todo^one(g)))return true;
        }
        return false;
    }
    bool check(const Packet& ev){
        for(auto& v:rows)v.clear();
        for(auto& v:clocks)v.clear();
        fill(fail,fail+p.k,0);
        Domain d;d.fill(one(p.n)-1);
        for(auto e:ev){
            for(auto v:clocks[e.t])if(v.g==e.g){
                for(Bits b=d[e.g];b;b&=b-1){
                    int a=ix(b);
                    auto& l=need[a][e.y];
                    for(int i=0;i<l.count;i++){
                        auto [base,q,j]=l.req[i];
                        if(!(allowed[q][j][v.y]&one(a)))d[e.g]&=~one(a);
                    }
                }
                if(!d[e.g])return false;
            }
            rows[e.g].push_back(e);clocks[e.t].push_back(e);
        }
#ifdef ORDERING
        advice=Guide{};
        int counts[82][82],ord[82][82];
        for(int j=0;j<p.n;j++){
            vector<int> seen(p.n);
            for(int y=0;y<p.n;y++){
                int x=p.book[(j+y)%p.n];
                counts[y][j]=count(p.book.begin(),p.book.end(),x);ord[y][j]=seen[x]++;
            }
        }
        advice.init(p,d,counts,ord);
#endif
        return search(d,Tape{},one(p.k)-1);
    }
};
template<class Method>void run(){
    Problem p;int count;
    while(cin>>p.n>>p.k>>count){
        assert(p.n<=82 && p.k<=83);
        vector<Packet> batch(count);
        for(auto& ev:batch){
            int n;cin>>n;ev.resize(n);
            for(auto& e:ev)cin>>e.g>>e.y>>e.t;
        }
        double slice;
        while(cin>>slice && slice>0){
            vector<int> book(p.n);for(auto& x:book)cin>>x;
            Method solver(p,book);
            int length;cin>>length;
            for(int i=0;i<length;i++){
                int index;cin>>index;
                p.nodes=0;
                double start=now();p.deadline=start+slice;
#ifdef ORDERING
                p.events.clear();p.T=0;p.book=book;p.limit=slice;
                for(auto& e:batch[index]){
                    p.events.push_back({e.g,e.y,e.t});p.T=max(p.T,e.t+1);
                }
#endif
                int status=2;
                try{status=solver.check(batch[index]);}catch(Cap&){}
                cout<<status<<" "<<p.nodes<<" "<<now()-start;
                if(status==1)for(int g=0;g<p.k;g++)cout<<" "<<p.a[g];
                cout<<"\n";
            }
            cout.flush();
        }
    }
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==2);
    if(string(argv[1])=="pairs")run<Pairs>();
    else run<Powers>();
}
