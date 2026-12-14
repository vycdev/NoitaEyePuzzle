// W731 Follow-up 4: a free choice of one translation at each clock.
// Two Boolean automata, one mapping letters into the future, one into the past.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <memory>
#include <set>
#include <string>
#include <vector>
using namespace std;

using M=uint32_t;
using Vec=vector<uint8_t>;
using Clock=std::chrono::steady_clock;
constexpr int CAP=5000000;
struct Mask {
    uint64_t v[3];
    void add(int k){v[k>>6]|=uint64_t(1)<<(k&63);}
    void add(Mask m){for(int j=0;j<3;j++)v[j]|=m.v[j];}
    void meet(Mask m){for(int j=0;j<3;j++)v[j]&=m.v[j];}
    bool empty()const{return !(v[0]|v[1]|v[2]);}
};
struct Rule {
    int id,A,N=82,m=9,L=8;
    int Q[30][82],inv[30][82];
    int y[9][48];
    int K()const{return A+2*(N-1);}
    // 0..A-1 row, A..A+N-2 column 1..N-1, rest output 1..N-1.
    int emit(const Vec &C,int p,int x,int k)const {
        if(k<A)return Q[(p+k)%A][C[x]];
        if(k<A+N-1)return Q[p][(C[x]+k-A+1)%N];
        return (Q[p][C[x]]+k-A-N+2)%N;
    }
    void invert(){
        for(int p=0;p<A;p++) {
            fill_n(inv[p],N,-1);
            for(int j=0;j<N;j++){
                assert(inv[p][Q[p][j]]==-1);
                inv[p][Q[p][j]]=j;
            }
        }
    }
    bool read(){
        if(!(cin>>id>>A))return false;
        for(int p=0;p<A;p++)for(int j=0;j<N;j++)cin>>Q[p][j];
        invert();return true;
    }
    void read_y(int n){
        for(int b=0;b<m;b++)for(int t=0;t<n;t++)cin>>y[b][t];
        assert(cin);
    }
};
struct Image {Mask options[32]; M image[192][32];};
struct Test {int depth=0, edges=0;bool ok=false, cap=false;
    char status()const{return cap?'?':ok?'+':'-';}};
struct Automaton {
    Image table[82];
    const Image *at[12][9];
    int L,m;
    M full;
    void assign(const Rule &c,int offset,bool reverse){
        L=c.L; m=c.m; full=(M(1)<<c.A)-1;
        for(int t=0;t<L;t++)for(int j=0;j<m;j++) {
            int b=reverse?m-1-j:j;
            int k=offset+(reverse?L-1-t:t);
            at[t][j]=&table[c.y[b][k]];
        }
    }
    void build(const Rule &c,const Vec &cols,bool reverse){
        int A=c.A,N=c.N;
        for(int y=0;y<N;y++){
            auto &u=table[y];
            for(int i=0;i<192;i++)u.image[i][30]=0;
            fill_n(u.options,32,Mask{});
            if(reverse)for(int k=0;k<c.K();k++)fill_n(u.image[k],A,0u);
        }
        if(reverse){
            for(int k=0;k<c.K();k++)for(int x=0;x<A;x++)for(int p=0;p<A;p++){
                auto &u=table[c.emit(cols,p,x,k)];
                u.image[k][x]|=M(1)<<p;
                u.options[x].add(k);
            }
        }else{
            int from[82];fill_n(from,N,-1);
            for(int x=0;x<A;x++){assert(from[cols[x]]<0);from[cols[x]]=x;}
            for(int y=0;y<N;y++){
                auto &u=table[y];
            for(int i=0;i<192;i++)u.image[i][30]=0;
                for(int k=0;k<c.K();k++){
                    int r=k<A?k:0;
                    int col=k>=A && k<A+N-1?k-A+1:0;
                    int v=k<A+N-1?y:(y+2*N+A-2-k)%N;
                    for(int p=0;p<A;p++){
                        int j=c.inv[(p+r)%A][v]-col;
                        int x=from[j<0?j+N:j];
                        u.image[k][p]=x<0?0:M(1)<<x;
                        if(x>=0)u.options[p].add(k);
                    }
                }
            }
        }
    }
    inline Mask possible(const Image *u,M m)const{
        auto a=u->options[__builtin_ctz(m)];
        for(m&=m-1;m;m&=m-1)a.add(u->options[__builtin_ctz(m)]);
        return a;
    }
    // Compute a child and the next support together. Stop as soon as the
    // intersection is empty. The incoming mask proves the current step.
#ifdef FAST
#include "fast.inc"
#endif
    bool visit(int t,const M *states,Mask mask,Test &r)const{
#ifdef FAST
        if(m==9 && t>=1 && t<=2 && t+1<L)return hot(t,states,mask,r);
#endif
        M child[9];
        for(int w=0;w<3;w++)for(uint64_t j=mask.v[w];j;j&=j-1){
            if(r.edges==CAP){r.cap=true;return false;}
            r.edges++;
            r.depth=max(r.depth,t+1);
            if(t+1==L)return true;
            int k=64*w+__builtin_ctzll(j);
            Mask allow{~0ull,~0ull,~0ull};
            for(int b=0;b<m;b++){
                auto &row=at[t][b]->image[k];
                M s=states[b],z=row[__builtin_ctz(s)];
                for(s&=s-1;s;s&=s-1)z|=row[__builtin_ctz(s)];
                assert(z);
                child[b]=z;
                allow.meet(possible(at[t+1][b],z));
                if(allow.empty())break;
            }
            if(!allow.empty() && visit(t+1,child,allow,r))return true;
            if(r.cap)return false;
        }
        return false;
    }
    Test solve(const Rule &c,int offset,bool reverse){
        assign(c,offset,reverse);
        Mask mask{~0ull,~0ull,~0ull};
        M domains[9];
        for(int b=0;b<m;b++){
            domains[b]=full;
            mask.meet(possible(at[0][b],full));
        }
        Test r;
        r.ok=visit(0,domains,mask,r);
        return r;
    }
};

vector<Vec> menu(int A,string bulk){
    set<Vec> uniq;
    for(int rule:{0,1})for(int a=0;a<82;a++)for(int b=0;b<82;b++){
        Vec cols;
        for(int x=0;x<A;x++)cols.push_back((a*(rule?82*x/A:x)+b)%82);
        if(int(set<int>(cols.begin(),cols.end()).size())==A)uniq.insert(cols);
    }
    ifstream f(bulk+"/columns"+to_string(A)+".dat",ios::binary);
    for(auto &cols:uniq)for(auto x:cols)assert(f.get()==x);
    assert(f.get()==EOF);
    return {uniq.begin(),uniq.end()};
}

void exhaust(Automaton &f,Automaton &r){
    Rule c;
    c.A=2;c.N=3;c.m=4;c.L=2;
    int cases=0,positive=0;
    for(int a=0;a<6;a++)for(int b=0;b<6;b++){
        for(int p=0;p<2;p++){
            int i=p?b:a;
            c.Q[p][0]=i%3;
            c.Q[p][1]=(i%3+1+i/3)%3;
            c.Q[p][2]=3-c.Q[p][0]-c.Q[p][1];
        }
        c.invert();
        for(int u=0;u<3;u++)for(int v=0;v<3;v++)if(u!=v){
            Vec cols{uint8_t(u),uint8_t(v)};
            f.build(c,cols,false);r.build(c,cols,true);
            bool gold[6561]={};
            for(int k=0;k<6;k++)for(int h=0;h<6;h++)for(int letters=0;letters<4096;letters++){
                int z=0;
                for(int j=0;j<4;j++){
                    int p=letters>>(3*j)&1,x=letters>>(3*j+1)&1,y=letters>>(3*j+2)&1;
                    z=z*9+3*c.emit(cols,p,x,k)+c.emit(cols,x,y,h);
                }
                gold[z]=true;
            }
            for(int z=0;z<6561;z++){
                int a0=z;
                for(int p=3;p>=0;p--)for(int t=1;t>=0;t--){c.y[p][t]=a0%3;a0/=3;}
                assert(f.solve(c,0,false).ok==gold[z] && r.solve(c,0,true).ok==gold[z]);
                cases++;positive+=gold[z];
            }
        }
    }
    assert(positive>0 && positive<cases);
    cerr<<"mixed decisions "<<cases<<" feasible "<<positive<<"\n";
}

#ifndef W731_FORK
int main(int argc,char **argv){
    assert(argc>=2);
    auto begin=Clock::now();
    auto elapsed=[&](){return chrono::duration<double>(Clock::now()-begin).count();};
    auto f=make_unique<Automaton>(),r=make_unique<Automaton>();
    string mode=argv[1];
    if(mode=="tiny"){exhaust(*f,*r);return 0;}
    assert(argc>=3);
    auto en=menu(27,argv[2]),fi=menu(30,argv[2]);
    int count=0; Rule c;
    while(c.read()){
        if(mode=="plant"){
            for(int q=0;q<2;q++){
                Vec cols(c.A); for(auto &x:cols){int n;cin>>n;x=n;}
                c.read_y(8);
                f->build(c,cols,false);r->build(c,cols,true);
                auto a=f->solve(c,0,false),b=r->solve(c,0,true);
                cout<<c.id<<' '<<q<<' '<<a.status()<<' '<<a.edges<<' '<<b.status()<<' '<<b.edges<<endl;
                assert(a.ok && b.ok);
            }
            continue;
        }
        assert(argc>=5);
        c.read_y(48);
        auto &vec=c.A==27?en:fi;
        for(int j=stoi(argv[3]);j<int(vec.size());j+=2){
            if(argc>5 && (c.id<stoi(argv[5]) || (c.id==stoi(argv[5]) && j<stoi(argv[6]))))continue;
            if(argc>7 && count==stoi(argv[7])){cerr<<"benchmark "<<count<<" time "<<elapsed()<<"\n";return 0;}
            if(elapsed()>stoi(argv[4])){cerr<<"stop at "<<count<<" time "<<elapsed()<<"\n";return 0;}
            f->build(c,vec[j],false);r->build(c,vec[j],true);
            for(int t=0;t<48;t+=8){
                auto a=f->solve(c,t,false),b=r->solve(c,t,true);
                cout<<c.id<<' '<<j<<' '<<t+50<<' '<<a.status()<<' '<<a.depth<<' '<<a.edges<<' '
                    <<b.status()<<' '<<b.depth<<' '<<b.edges<<'\n';
                if(!a.cap && !b.cap){
                    assert(a.ok==b.ok);
                    if(!a.ok)break;
                }
            }
            if(++count%500==0 || count==100){
                cout.flush();
                cerr<<count<<" done, table "<<c.id<<" time "<<elapsed()<<"\n";
            }
        }
    }
    cerr<<"completed "<<count<<" in "<<elapsed()<<" s\n";
}
#endif
