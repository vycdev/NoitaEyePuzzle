#include "poly.hpp"
// Seven zero rows per field encoding in each output position.
using Seven=array<P,7>;
using Code=vector<Seven>;

inline void emit(const Seven& a,const Seven& b,const Seven& c,int route){
    P g;
    for(int h=0;h<7;h++){
        int i=route?6-h:h;
        P v;
        for(int j=0;j<N;j++) v.v[j]=a[i].v[j]^b[i].v[j]^c[i].v[j];
        g=route?low_gcd(g,v):high_gcd(g,v);
        if(g.hi()==0) break;
    }
    int z=g.hi()+1;
    cout.put(char(z&255));cout.put(char(z>>8));
}
int main(){
    int route,na,nb,ntrip;
    if(!(cin>>route>>na>>nb>>ntrip)) return 1;
    array<array<Code,3>,3> table;
    for(int f=0;f<3;f++){
        int q=f?nb:na;
        int n=f?4:3;
        vector<Seven> base(n);
        for(auto& col:base) for(auto& p:col){
            for(auto& x:p.v) cin>>x;
            assert(p.hi()+9<64*(N-1));
        }
        for(int pos=0;pos<3;pos++) table[f][pos].resize(q);
        for(int ix=0;ix<q;ix++){
            for(int j=0;j<n;j++){
                unsigned v;
                cin>>v;
                assert(v>0&&v<8);
                for(int pos=0;pos<3;pos++){
                    for(int i=0;i<7;i++){
                        P& p=table[f][pos][ix][i];
                        if(!route){
                            for(int bit=0;bit<3;bit++) if(v>>bit&1){
                                int top=base[j][i].hi();
                                if(top>=0) p.add(base[j][i],pos*3+bit,top);
                            }
                        }else{
                            // Each input is a single lane. Expand coefficients by
                            // the field code bits directly, without polynomial shifts.
                            for(int limb=0;limb<N;limb++){
                                U a=base[j][i].v[limb];
                                while(a){
                                    int k=limb*64+__builtin_ctzll(a)+3*pos;
                                    p.v[k/64]^=U(v)<<(k%64);
                                    if(k%64>61) p.v[k/64+1]^=v>>(64-k%64);
                                    a&=a-1;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    vector<int> la,lb;
    int m,r;
    cin>>m>>r;
    la.resize(m);lb.resize(r);
    for(auto& x:la) cin>>x;
    for(auto& x:lb) cin>>x;
    vector<array<int,3>> triples(ntrip);
    for(auto& z:triples) for(auto& x:z) cin>>x;
    assert(cin);
    array<int,3> place={0,1,2};
    do{
        auto& A=table[0][place[0]];
        auto& B=table[1][place[1]];
        auto& C=table[2][place[2]];
        for(int a:la) for(int b:lb) for(int c:lb) emit(A[a],B[b],C[c],route);
        for(auto [a,b,c]:triples) emit(A[a],B[b],C[c],route);
        cerr<<"completed positions "<<place[0]<<place[1]<<place[2]<<'\n';
    }while(next_permutation(place.begin(),place.end()));
}
