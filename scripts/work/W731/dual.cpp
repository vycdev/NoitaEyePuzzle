// Simultaneous free shifts, raw c21 onward. Include only Case and low-level helpers.
#define W731_LIB
#include "search.cpp"
#include <random>
using Node=array<Set,5>; // first cluster, W2,E3,W3, last cluster
constexpr int W=15; // ceil(30^2 / 64)
inline int part(Set v,int i){return (v>>(5*i))&31;}
inline Set join3(int x,int y,int z){return x+32*y+1024*z;}
using Grid=array<uint64_t,W>;

// Encode shared offsets by (addressed E4 row, current E4 letter).  This
// uniquely determines the output shift; the old E4 letter is gauged to 0.
struct Relative {
    Grid allow[9][30];
    int8_t rank[9][30][900];
    int A, words;
    bool before, split;
    void prepare(const Case &c,int t,int fork){
        A=c.A; words=(A*A+63)/64;
        before=t<fork;split=t==fork;
        int inv[30][82];
        for(int p=0;p<A;p++) {
            fill_n(inv[p],c.N,-1);
            for(int x=0;x<A;x++)inv[p][c.Q[p][x]]=x;
        }
        for(int b=0;b<9;b++)for(int p=0;p<A;p++){
            auto &g=allow[b][p];g.fill(0);
            for(int k=0;k<A*A;k++){
                int r=k/A,h=k%A;
                int col=(c.Y[b][t]+c.N-c.Y[6][t]+c.Q[r][h])%c.N;
                int x=inv[(r+p)%A][col];
                rank[b][p][k]=x<0?-1:(x+A-h)%A;
                if(x>=0)g[k/64]|=uint64_t(1)<<(k%64);
            }
        }
        if(split)for(int p=0;p<A;p++)for(int j=0;j<words;j++)
            allow[0][p][j]&=allow[1][p][j]&allow[2][p][j];
    }
    inline Set image(int b,Set m,int k)const {
        Set z=0;
        for(;m;m&=m-1){
            int x=rank[b][__builtin_ctz(m)][k];
            if(x>=0)z|=rankbit(x);
        }
        return z;
    }
    inline void restrict_set(int b,Set m,Grid &g) const {
        auto &x=allow[b][__builtin_ctz(m)];
        if(!(m&(m-1))){
            for(int j=0;j<words;j++)g[j]&=x[j];
        }else{
            Grid z=x;
            for(m&=m-1;m;m&=m-1){
                auto &y=allow[b][__builtin_ctz(m)];
                for(int j=0;j<words;j++)z[j]|=y[j];
            }
            for(int j=0;j<words;j++)g[j]&=z[j];
        }
    }
    void expand(const Node &v,vector<Node> &dst,int limit)const{
        int u=part(v[4],1),w=part(v[4],2);
        Grid g=allow[7][u];
        for(int j=0;j<words;j++)g[j]&=allow[8][w][j];
        if(before || split)restrict_set(0,v[0],g);
        else for(int b=0;b<3;b++){
            auto &s=allow[b][part(v[0],b)];
            for(int j=0;j<words;j++)g[j]&=s[j];
        }
        for(int b=3;b<=5;b++)restrict_set(b,v[b-2],g);
        for(int j=0;j<words;j++)for(uint64_t m=g[j];m;m&=m-1){
            int k=j*64+__builtin_ctzll(m);
            Node z={0,image(3,v[1],k),image(4,v[2],k),image(5,v[3],k),
                    join3(0,rank[7][u][k],rank[8][w][k])};
            if(split){
                for(Set q=v[0];q;q&=q-1) {
                    int p=__builtin_ctz(q);
                    if(!(allow[0][p][j]&(uint64_t(1)<<(k%64))))continue;
                    z[0]=join3(rank[0][p][k],rank[1][p][k],rank[2][p][k]);
                    dst.push_back(z);
                    if(int(dst.size())>limit)return;
                }
            }else{
                z[0]=before?image(0,v[0],k):join3(rank[0][part(v[0],0)][k],
                    rank[1][part(v[0],1)][k],rank[2][part(v[0],2)][k]);
                dst.push_back(z);
                if(int(dst.size())>limit)return;
            }
        }
    }
};

// Check each possible row shift explicitly. For each actual row, tabulate
// the set of output shifts from forward letter trials. Re-anchor at E5.
struct Absolute {
    Bits ok[9][30];
    int8_t next[9][30][82];
    int A,N;
    bool before,split;
    void prepare(const Case &c,int t,int fork){
        before=t<fork; split=t==fork; A=c.A; N=c.N;
        for(int b=0;b<9;b++)for(int j=0;j<A;j++){
            ok[b][j]=0;
            fill_n(next[b][j],N,-1);
            for(int x=0;x<A;x++) {
                int s=(c.Y[b][t]-c.Q[j][x]+N)%N;
                next[b][j][s]=x;
                ok[b][j]|=digit(s);
            }
        }
    }
    inline int row(int k,int p)const{return k+p<A?k+p:k+p-A;}
    inline Bits options(int b,Set domain,int r)const{
        Bits s=0;
        for(;domain;domain&=domain-1)s|=ok[b][row(r,__builtin_ctz(domain))];
        return s;
    }
    inline int one(int b,int r,int p,int s,int offset)const{
        int v=next[b][row(r,p)][s];
        assert(v>=0);
        return (v+offset)%A;
    }
    inline Set many(int b,int r,Set d,int s,int offset)const{
        Set z=0;
        for(;d;d&=d-1){
            int x=next[b][row(r,__builtin_ctz(d))][s];
            if(x>=0)z|=rankbit((x+offset)%A);
        }
        assert(z);return z;
    }
    void expand(const Node &v,vector<Node> &dst,int limit) const {
        int p=part(v[4],0),q=part(v[4],1);
        for(int r=A-1;r>=0;r--){
            Bits feasible=ok[6][row(r,p)]&ok[7][row(r,q)]&ok[8][r];
            if(!feasible)continue;
            for(int b=5;b>=3 && feasible;b--)feasible&=options(b,v[b-2],r);
            if(!feasible)continue;
            if(before)feasible&=options(0,v[0],r);
            else if(!split)for(int b=2;b>=0;b--)feasible&=ok[b][row(r,part(v[0],b))];
            // At the fork trial each common first-cluster letter literally.
            for(Set m=split?v[0]:1;m;m&=m-1){
                Bits mask=feasible;
                int old=__builtin_ctz(m);
                if(split)for(int b=0;b<3;b++)mask&=ok[b][row(r,old)];
                for(;mask;mask&=mask-1) {
                    int s=low(mask);
                    int offset=A-next[8][r][s];
                    Node z{};
                    z[4]=join3(one(6,r,p,s,offset),one(7,r,q,s,offset),0);
                    for(int b=5;b>=3;b--)z[b-2]=many(b,r,v[b-2],s,offset);
                    if(before)z[0]=many(0,r,v[0],s,offset);
                    else for(int b=0;b<3;b++){
                        int x=one(b,r,split?old:part(v[0],b),s,offset);
                        z[0]|=Set(x)<<(5*b);
                    }
                    dst.push_back(z);
                    if(int(dst.size())>limit)return;
                }
            }
        }
    }
};

template<class T> Result dual(const Case &c,int fork,int budget=LIMIT){
    Set all=rankbit(c.A)-1;
    vector<Node> src{{all,all,all,all,0}},dst;
    Result r;
    T step;
    for(int t=0;t<int(c.Y[0].size());t++){
        step.prepare(c,t,fork);
        dst.clear();
        for(auto &v:src){
            step.expand(v,dst,budget-r.edges);
            if(int(dst.size())>budget-r.edges){
                r.edges=budget; r.cap=true; return r;
            }
        }
        r.edges+=int(dst.size());
        sort(dst.begin(),dst.end());
        dst.erase(unique(dst.begin(),dst.end()),dst.end());
        r.widths.push_back(int(dst.size()));
        if(dst.empty())return r;
        r.depth++;
        src.swap(dst);
    }
    r.success=true;
    return r;
}

Result compare(const Case &c,int fork){
    auto r=dual<Relative>(c,fork);
    auto q=dual<Absolute>(c,fork);
    agree(r,q);
    return r;
}

// Exhaustive reference on three clocks. Try every pair of common digits
// per clock and every allowed incoming rank, without changing coordinates.
bool brute(const Case &c){
    for(int path=0;path<216;path++){
        bool good=true;
        for(int j:{0,3,4,5,6}) {
            bool any=false;
            for(int p=0;p<2 && !any;p++){
                bool ok=true;
                for(int b=j;b<j+(j==0||j==6?3:1) && ok;b++){
                    int v=p;
                    for(int t=0,u=path;t<3;t++,u/=6){
                        int e=-1;
                        for(int x=0;x<2;x++)if((c.Q[(v+u%2)%2][x]+u%6/2)%3==c.Y[b][t])e=x;
                        if(e<0){ok=false;break;}v=e;
                    }
                }
                any=ok;
            }
            if(!any){good=false;break;}
        }
        if(good)return true;
    }
    return false;
}
void check_dual(){
    int n=0,sat=0;
    for(int table=0;table<36;table++)for(int code=0;code<216;code++)for(int flip:{0,1}) {
        Case c{0,2,3,0,9,{},vector<vector<int>>(9,vector<int>(3)),{}};
        for(int i:{table%6,table/6})c.Q.push_back({i%3,(i%3+1+i/3)%3});
        for(int b=0;b<9;b++){
            int old=b<3?1:b>=6?0:b%2;
            for(int t=0,u=code;t<3;t++,u/=6){
                int x=(((t==0&&b<3)?0:b)+table+(u>>1))%2;
                c.Y[b][t]=(c.Q[(old+u%2)%2][x]+u%6/2)%3;
                old=x;
            }
        }
        if(flip)c.Y[7][code%3]=(1+c.Y[7][code%3])%3;
        auto r=compare(c,1);
        assert(!r.cap && r.success==brute(c) && (flip || r.success));
        n++;sat+=r.success;
    }
    assert(sat<n);cerr<<"tiny dual "<<n<<" feasible "<<sat<<"\n";
}
int main(int argc,char **argv){
    assert(argc>=2);
    string mode=argv[1];
    if(mode=="tiny"){check_dual();return 0;}
    Case c; auto begin=chrono::steady_clock::now();
    while(c.read()){
        if(argc>2 && c.id/4%2!=stoi(argv[2]))continue;
        assert(c.m==9 && c.Y[0].size()==49);
        for(int t=0;t<4;t++)assert(c.Y[0][t]==c.Y[1][t] && c.Y[0][t]==c.Y[2][t]);
        auto r=compare(c,4);
        cout<<c.id<<' '<<r.status()<<' '<<r.depth<<' '<<r.edges;
        for(auto n:r.widths)cout<<' '<<n;
        cout<<endl;
        if(mode=="plant")assert(r.success);
        cerr<<c.id<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<"\n";
    }
    return 0;
}
