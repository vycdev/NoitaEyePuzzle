// Prefix D. True rank halves with carries. No reference choice beyond supplied Y.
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
using mask_t=uint64_t;
struct Halves{
    mask_t low,high;
};
int size_of(mask_t n){return __builtin_popcountll(n);}
template<int P> struct Options{
    Halves shifts[2*P];
    mask_t required;
    int pairs;
    void init(Halves h){
        mask_t keep=(mask_t(1)<<P)-1;
        required=h.low&h.high;
        pairs=size_of(required);
        for(int i=0;i<2*P;i++){
            shifts[i]=h;
            // Advancing one slot carries the top of each half into the other.
            mask_t a=(h.low<<1)|(h.high>>(P-1));
            mask_t b=(h.high<<1)|(h.low>>(P-1));
            h={a&keep,b&keep};
        }
    }
};

template<int P> struct Prover{
    static constexpr mask_t all=(mask_t(1)<<P)-1;
    Options<P> constraints[160];
    int N,maxA,maxD;
    long long budget,calls;

    template<bool full>
    int recurse(int layer,mask_t a,mask_t b){
        if(layer==N)return 1;
        if(++calls>budget)return 2;
        const auto& c=constraints[layer];
        if(!full){
            for(int j=P-1;j>=0;j--){
                auto r=c.shifts[j];
                mask_t cover=a|r.low|r.high;
                if(size_of(cover)>maxA)continue;
                int out=recurse<false>(layer+1,cover,0);
                if(out || a==cover)return out;
            }
            return 0;
        }
        mask_t both=a&b;
        int available=maxD-size_of(both);
        mask_t moves=all;
        if(available<c.pairs){
            mask_t p=c.required;
            moves=available?0:all;
            while(p){
                int z=__builtin_ctzll(p);p&=p-1;
                mask_t map=((both>>z)|(both<<(P-z)))&all;
                if(available) moves|=map; else moves&=map;
            }
        }
        while(moves){
            int k=__builtin_ctzll(moves);moves&=moves-1;
            for(int j=k;j<2*P;j+=P){
                const auto& r=c.shifts[j];
                mask_t left=a|r.low,right=b|r.high;
                if(size_of(left&right)>maxD || size_of(left)+size_of(right)>maxA)continue;
                int out=recurse<true>(layer+1,left,right);
                if(out || (left==a&&right==b))return out;
            }
        }
        return 0;
    }
    int solve(const vector<Halves>& rows,int A,int cap,bool full,long long bound){
        N=0;calls=0;budget=bound;maxA=A;maxD=cap;
        vector<Halves> groups[64];
        for(auto it=rows.rbegin();it!=rows.rend();it++){
            auto r=*it;
            if(!full)r={r.low|r.high,0};
            int d=size_of(r.low&r.high),s=size_of(r.low)+size_of(r.high);
            if(d>cap || s>A)return 0;
            if(s>1)groups[10*d+s].push_back(r);
        }
        for(int k=63;k>0;k--) for(auto r:groups[k]) constraints[N++].init(r);
        if(!N)return 1;
        auto initial=constraints[0].shifts[0];
        return full?recurse<true>(1,initial.low,initial.high):recurse<false>(1,initial.low,0);
    }
};
template<int P> void control(){
    int n,A,q;
    Prover<P> prover;
    while(cin>>n>>A>>q){
        vector<Halves> rows(n);
        for(auto& row:rows){
            mask_t even,odd;cin>>even>>odd;
            for(int k=0;k<2*P;k++){
                if(((k%2?odd:even)>>(k%P))&1) (k<P?row.low:row.high)|=mask_t(1)<<(k%P);
            }
        }
        cout<<prover.solve(rows,A,q,true,10000000)<<' '<<prover.solve(rows,A,0,false,10000000)<<'\n';
    }
}
using Packet=vector<array<int,9>>;
vector<Halves> read_columns(const Packet& ranks,int a,int b,int L){
    vector<Halves> out(L);
    for(int p=0;p<9;p++){
        int one=0,two=0;
        for(int t=0;t<L && ranks[t][p]>=0;t++){
            int z=(ranks[t][p]-ranks[t][4]+82*163-a*one-b*two)%82;
            (z<41?out[t].low:out[t].high)|=mask_t(1)<<(z%41);
            two=one;one=z;
        }
    }
    return out;
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(argc==2){
        if(atoi(argv[1])==3)control<3>();else control<41>();
        return 0;
    }
    assert(argc==4);
    int target=atoi(argv[1]);
    long long nodes=atoll(argv[2]);
    double cap=atof(argv[3]);
    vector<Packet> data(12);
    for(auto& cells:data){
        int n;cin>>n;
        cells.resize(n);
        for(auto& row:cells)for(auto& x:row)cin>>x;
    }
    Prover<41> solver;
    int id,requests;
    long long wide=0,exact=0;
    cout<<fixed<<setprecision(5);
    while(cin>>id>>requests){
        auto& ranks=data[id/1681];
        int n=target?target:ranks.size();
        int word=0;
        for(int s=4;s>=0;s--){
            int status=3;
            if((requests>>s)&1){
                int a=(id%1681)/41+(s>2?41:0);
                int b=id%41+((s && !(s%2))?41:0);
                auto rows=read_columns(ranks,a,b,n);
                status=solver.solve(rows,s?30:24,s?5:0,s!=0,nodes);
                (s?exact:wide)+=solver.calls;
            }
            word=4*word+status;
        }
        double elapsed=double(clock())/CLOCKS_PER_SEC;
        cout<<id<<' '<<word<<' '<<wide<<' '<<exact<<' '<<elapsed<<'\n';
        if(elapsed>cap)return 2;
    }
}
