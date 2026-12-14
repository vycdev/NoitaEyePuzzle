// C: full CRT occupancy for few doubled sites, projected cover otherwise.
// All tests return booleans or UNKNOWN. Never emit a chart or a running digit.
#include <cstdint>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <iomanip>
#include <ctime>
#include <string>
using namespace std;
using Mask=uint64_t;
struct Pair { Mask e,o; };
using Stream=vector<array<int,9>>;
inline int sz(Mask x){return __builtin_popcountll(x);}
template<int P> inline Mask nextrot(Mask x){
    return ((x<<1)&((Mask(1)<<P)-1))|(x>>(P-1));
}

template<int P> struct Pattern{
    Pair shifted[P];
    int count,opposite;
    int positions[9];
    void make(Pair r){
        count=sz(r.e)+sz(r.o);
        Mask z=r.e&r.o;
        opposite=0;
        for(int i=0;i<P;i++) if((z>>i)&1) positions[opposite++]=i;
        for(int k=0;k<P;k++){
            shifted[k]=r;
            r={nextrot<P>(r.e),nextrot<P>(r.o)};
        }
    }
};

template<int P> struct Cover{
    int A,cap,N;
    long long budget,nodes;
    Pattern<P> c[160];
    int projected(int i,Mask S){
        if(i==N)return 1;
        if(++nodes>budget)return 2;
        for(auto& row:c[i].shifted){
            Mask z=row.e|S;
            if(sz(z)>A)continue;
            int k=projected(i+1,z);
            if(k || z==S)return k;
        }
        return 0;
    }
    inline int add(int j,Mask e,Mask o,Mask a,Mask b){
        Mask x=e|a,y=o|b;
        if(sz(x)+sz(y)>A || sz(x&y)>cap)return 0;
        if(x==e && y==o)return 3; // no new occupancy, dominates all placements
        return full(j+1,x,y);
    }
    inline int try_both(int i,Mask e,Mask o,Pair r){
        int v=add(i,e,o,r.e,r.o);
        if(v || r.e==r.o)return v;
        return add(i,e,o,r.o,r.e);
    }
    int full(int i,Mask e,Mask o){
        if(i==N)return 1;
        if(++nodes>budget)return 2;
        const auto& row=c[i];
        Mask occupied=e&o;
        int left=cap-sz(occupied);
        if(left<row.opposite){
            // Of any left+1 double sites at least one must land on an existing pair.
            Mask possible=0;
            while(occupied){
                int y=__builtin_ctzll(occupied);occupied&=occupied-1;
                for(int h=0;h<=left;h++){
                    int k=y-row.positions[h];
                    possible|=Mask(1)<<(k<0?k+P:k);
                }
            }
            while(possible){
                int k=__builtin_ctzll(possible);possible&=possible-1;
                auto z=row.shifted[k];
                if(sz((e&o)|(z.e&z.o))>cap)continue;
                int v=try_both(i,e,o,z);
                if(v==3)return full(i+1,e,o);
                if(v)return v;
            }
        }else for(auto& z:row.shifted){
            int v=try_both(i,e,o,z);
            if(v==3)return full(i+1,e,o);
            if(v)return v;
        }
        return 0;
    }
    int test(vector<Pair> input,bool exact,int limit,int doubles,long long maxnodes){
        N=0;nodes=0;budget=maxnodes;A=limit;cap=doubles;
        vector<pair<int,Pair>> rows;
        for(auto p:input){
            if(!exact)p={p.e|p.o,0};
            int n=sz(p.e)+sz(p.o),d=sz(p.e&p.o);
            if(n>A || d>cap) return 0;
            if(n>1)rows.push_back({100*d+n,p});
        }
        if(!rows.size())return 1;
        stable_sort(rows.begin(),rows.end(),[](auto& a,auto& b){return a.first>b.first;});
        for(auto& row:rows)c[N++].make(row.second);
        auto r=c[0].shifted[0];
        return exact?full(1,r.e,r.o):projected(1,r.e);
    }
};

vector<Pair> columns(const Stream& in,int a,int b,int horizon){
    int h[160]={1};
    vector<Pair> out;
    // h is the causal inverse of 1+a z+b z^2.
    for(int t=1;t<horizon;t++)
        h[t]=(82*164-a*h[t-1]-(t>1?b*h[t-2]:0))%82;
    for(int t=0;t<horizon;t++){
        Pair row{0,0};
        for(int j=0;j<9;j++)if(in[t][j]>=0){
            int z=0;
            for(int i=0;i<=t;i++)z+=in[t-i][j]*h[i];
            (z%2?row.o:row.e)|=Mask(1)<<(z%41);
        }
        out.push_back(row);
    }
    return out;
}

template<int P> void controls(){
    int n,a,d;
    Cover<P> search;
    while(cin>>n>>a>>d){
        vector<Pair> c(n);
        for(auto& r:c)cin>>r.e>>r.o;
        cout<<search.test(c,true,a,d,10000000)<<' '<<search.test(c,false,a,0,10000000)<<'\n';
    }
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(argc==2){
        if(stoi(argv[1])==3)controls<3>();
        else controls<41>();
        return 0;
    }
    assert(argc==4);
    int target=stoi(argv[1]);
    long long bound=stoll(argv[2]);
    double seconds=stod(argv[3]);
    Cover<41> search;
    vector<Stream> data(12);
    for(auto& v:data){
        int n;cin>>n;v.resize(n);
        for(auto& row:v)for(int& x:row)cin>>x;
    }
    cout<<fixed<<setprecision(5);
    int req,group;
    long long narrow=0,wide=0;
    while(cin>>group>>req){
        int trace=group/1681;
        int i=group%41,j=group/41%41;
        int L=target?target:data[trace].size();
        int response=0;
        for(int h=0;h<5;h++){
            int code=3;
            if((req>>h)&1){
                int a=j+41*(h>=3);
                int b=i+41*(h==2||h==4);
                auto rows=columns(data[trace],a,b,L);
                code=h?search.test(rows,true,30,5,bound):search.test(rows,false,24,0,bound);
                (h?narrow:wide)+=search.nodes;
            }
            response|=code<<(h*2);
        }
        double elapsed=double(clock())/CLOCKS_PER_SEC;
        cout<<group<<' '<<response<<' '<<wide<<' '<<narrow<<' '<<elapsed<<'\n';
        if(elapsed>seconds)return 2;
    }
}
