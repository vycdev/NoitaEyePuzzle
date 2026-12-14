#include "decision.hpp"
#include <iostream>
#include <fstream>
#include <string>
#include <ctime>
#include <sys/resource.h>
using namespace feedback;
constexpr int N=80, K=34;
using W=uint64_t;
using Text=vector<uint8_t>;
using Row=array<uint8_t,N>;
using Matches=vector<int>[K][N+1];
struct Menu {
    Row z[K];
    int k;
    W eq[N][N]{};
    vector<pair<int,int>> repeated[K];
    void prepare(){
        for(int i=0;i<N;i++)for(int j=0;j<i;j++)
            for(int t=0;t<k;t++) if(z[t][i]==z[t][j]){
                eq[i][j]|=W(1)<<t;
                repeated[t].emplace_back(i,j);
            }
    }
    void read(int m){
        k=m;
        assert(0<k && k<=K);
        for(int i=0;i<k;i++)for(auto& v:z[i]){
            int b;cin>>b;assert(cin && 0<=b && b<82);v=b;
        }
        prepare();
    }
};
// A. Walk the lists of earlier events in each row. As d grows, the
// sentinel list extends by one. Once it fails it cannot pass again.
void scan_rows(const Menu& m,const uint8_t* w,int offset,Matches& hit){
    W empty=(W(1)<<m.k)-1;
    for(int d=1;d<=N;d++){
        for(int j=0;j<d-1;j++){
            W eq=m.eq[d-1][j];
            empty&=(w[d-1]==w[j]?eq:~eq);
        }
        if(!empty) return;
        W live=empty;
        int head[MAXA],prev[N]; fill_n(head,MAXA,-1);
        for(int t=d;t<N && live;t++){
            int h=w[t-d];
            for(int j=head[h];j>=0;j=prev[j]){
                W eq=m.eq[t][j];
                live&=(w[t]==w[j]?eq:~eq);
                if(!live)break;
            }
            prev[t]=head[h];head[h]=t;
        }
        while(live){
            hit[__builtin_ctzll(live)][d].push_back(offset);
            live&=live-1;
        }
    }
}
// B. Bit d-1 of match(i,j) means the two contexts coincide. The next
// pair on the same diagonal uses (match << 1) | (w[i]==w[j]). The
// initial bits are zero when only one previous position is a sentinel.
struct Diagonals {
    Bits same[N][N];
    int prev[N];
    explicit Diagonals(const uint8_t* w){
        int pos[MAXA];fill_n(pos,MAXA,-1);
        for(int i=0;i<N;i++){
            prev[i]=pos[w[i]];pos[w[i]]=i;
            for(int j=0;j<i;j++){
                if(!j) same[i][j]=~Bits(0)<<i;
                else same[i][j]=(same[i-1][j-1]<<1) | (w[i-1]==w[j-1]);
            }
        }
    }
};
void scan_lags(const Menu& m,const uint8_t* w,int offset,Matches& hit){
    Diagonals g(w);
    Bits active=(Bits(1)<<N)-1;
    struct Ex {Bits same;W flags;};
    Ex irregular[N*N/2]; int n=0;
    for(int i=1;i<N;i++)for(int j=g.prev[i];j>=0;j=g.prev[j]){
        if(!m.eq[i][j]) {
            active&=~g.same[i][j];
            if(!active)return;
        }else irregular[n++]={g.same[i][j],m.eq[i][j]};
    }
    for(int t=0;t<m.k;t++){
        Bits b=active;
        for(int a=n-1;a>=0 && b;--a) if(!(irregular[a].flags>>t&1)) b&=~irregular[a].same;
        if(!b)continue;
        for(auto [i,j]:m.repeated[t]) if(w[i]!=w[j]){
            b&=~g.same[i][j];
            if(!b)break;
        }
        while(b){
            int d=W(b)?__builtin_ctzll(W(b)):64+__builtin_ctzll(W(b>>64));
            hit[t][d+1].push_back(offset); b&=b-1;
        }
    }
}
bool construct(int a,Trial u,Trial v){
    int f[MAXA+1][MAXA],r[MAXA+1][82];
    for(int i=0;i<=a;i++){fill_n(f[i],a,-1);fill_n(r[i],82,-1);}
    for(auto w:{u,v}) for(int i=0;i<N;i++){
        int h=i<w.d?a:w.letters[i-w.d],x=w.letters[i],z=w.z[i];
        if((f[h][x]!=-1 && f[h][x]!=z)||(r[h][z]!=-1 && r[h][z]!=x))return false;
        f[h][x]=z;r[h][z]=x;
    }
    return true;
}
bool crosscheck(Trial u,Trial v) {
    // Precondition: each side is feasible.
    for(int i=N-1;i>=0;i--)for(int j=N-1;j>=0;j--){
        if((i<u.d?-1:int(u.letters[i-u.d]))!=(j<v.d?-1:int(v.letters[j-v.d])))continue;
        if((u.letters[i]==v.letters[j])!=(u.z[i]==v.z[j]))return false;
    }
    return true;
}
double seconds(){return double(clock())/CLOCKS_PER_SEC;}

int main(int argc,char **argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    bool second=argv[1][0]=='B';
    Test test=second?linear<82>:graph<82>;
    ofstream output(argv[2],ios::binary);
    int k;cin>>k;
    Menu m[2];for(auto& t:m)t.read(k);
    string name;
    int a,n,count;
    while(cin>>name>>a>>n>>count){
        assert(0<a && a<=MAXA);
        Text b(n);
        for(auto& c:b){int j;cin>>j;assert(cin && j>=0 && j<a);c=j;}
        vector<int> starts(count);
        for(int& i:starts){cin>>i;assert(cin && i>=0 && i+N<=n);}
        Matches hits[2];
        for(int p=0;p<2;p++){
            auto fn=second?scan_lags:scan_rows;
            for(int j=0;j<count;j++){
                int i=starts[j];
                fn(m[p],b.data()+i,i,hits[p]);
                if(!(j%8192) && seconds()>1485)return 2;
            }
        }
        for(int t=0;t<k;t++)for(int d=1;d<=N;d++){
            int sums[2]={},num[2];
            auto trial=[&](int p,int i){return Trial{b.data()+i,m[p].z[t].data(),d};};
            for(int p=0;p<2;p++){
                auto& v=hits[p][t][d];
                num[p]=v.size();
                for(int i:v){
                    Trial u=trial(p,i);
                    auto r=test(equations(a,u,N));
                    output.write((char*)&i,sizeof i);output.put(r);
                    sums[p]+=r==PASS;
                }
            }
            if(!num[0] && !num[1]) continue;
            int both=0,add=0,done=0;
            for(int i:hits[0][t][d]){
                for(int j:hits[1][t][d]){
                    if(done==2000000)break;
                    auto u=trial(0,i),v=trial(1,j);
                    bool pass=second?crosscheck(v,u):construct(a,u,v);
                    done++;
                    if(pass){
                        both++;
                        auto r=test(equations(a,u,N,v));
                        output.write((char*)&i,sizeof i);output.write((char*)&j,sizeof j);output.put(r);
                        add+=r==PASS;
                    }
                    if(!(done%8192) && seconds()>1485)return 2;
                }
                if(done==2000000)break;
            }
            cout<<name<<" "<<t<<" "<<d<<" "<<num[0]<<" "<<num[1]<<" "<<sums[0]<<" "<<sums[1]
                <<" "<<done<<" "<<both<<" "<<add<<"\n";
        }
        assert(output.good());
        cout<<"end "<<name<<" "<<count<<" "<<seconds()<<endl;
    }
}
