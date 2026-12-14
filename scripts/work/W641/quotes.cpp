// Relax the two title clocks completely, but keep one letter per title.
// Compute edit counts only. No path, coefficient or source is selected.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
constexpr int M=83;
constexpr Bits ONE=1, FULL=(ONE<<M)-1;
using Vec=vector<int>;
using Matrix=array<array<int,M>,M>;
Bits shifts[M][M], possible[M][M];

void setup(string U,string V){
    for(int q=0;q<M;q++) for(int p=0;p<M;p++) {
        shifts[q][p]=possible[q][p]=0;
    }
    for(int q=0;q<M;q++) for(int p=0;p<M;p++) for(char a:U) for(char b:V) {
        int d=((a-64)*p+(b-64)*q)%M;
        shifts[q][p]|=ONE<<d;
    }
    for(int q=0;q<M;q++) for(int d=0;d<M;d++) for(char b:V) for(char a:U){
        int res=(d+M*M-(b-64)*q)%M;
        for(int p=0;p<M;p++) if((a-64)*p%M==res) possible[q][d]|=ONE<<p;
    }
    for(int q=0;q<M;q++) for(int p=0;p<M;p++) for(int d=0;d<M;d++)
        assert(((shifts[q][p]>>d)&1)==((possible[q][d]>>p)&1));
}

int indexof(Bits b){
    unsigned long long low=b;
    return low?__builtin_ctzll(low):64+__builtin_ctzll((unsigned long long)(b>>64));
}

// Prefix table indexed by recent q then older p. Each cost class reaches
// a union of possible shifts. Charge for the next source rank once.
int prefix(const Vec& x,const Vec& y){
    Matrix a,b;
    Matrix *src=&a,*dst=&b;
    for(int q=0;q<M;q++) for(int p=0;p<M;p++) a[q][p]=(q!=x[1])+(p!=x[0]);
    for(int t=2;t<(int)x.size();t++){
        for(int q=0;q<M;q++) {
            Bits cost[M+1]={};
            for(int p=0;p<M;p++) cost[(*src)[q][p]]|=shifts[q][p];
            Bits left=FULL;
            for(int c=0;left && c<=t;c++){
                Bits fresh=left&cost[c];
                left^=fresh;
                while(fresh){
                    int r=(y[t]+M-indexof(fresh))%M;
                    (*dst)[r][q]=c+(r!=x[t]);
                    fresh&=fresh-1;
                }
            }
            assert(!left);
        }
        swap(src,dst);
    }
    int z=M;
    for(auto& row:*src) z=min(z,*min_element(row.begin(),row.end()));
    return z;
}

// Suffix via residual-to-predecessor sets. Charge for the oldest symbol
// as it leaves the interval. Independently enumerate the cheapest successors.
int suffix(const Vec& x,const Vec& y){
    Matrix a,b;
    Matrix *src=&a,*dst=&b;
    int n=x.size();
    for(int q=0;q<M;q++) for(int r=0;r<M;r++) a[q][r]=(q!=x[n-2])+(r!=x[n-1]);
    for(int t=n-1;t>=2;t--){
        for(int q=0;q<M;q++) {
            auto &row=(*src)[q];
            int lo=*min_element(row.begin(),row.end());
            Bits pending=FULL;
            for(int c=lo;pending;++c) {
                assert(c<=n);
                for(int r=0;r<M && pending;r++) if(row[r]==c) {
                    int d=y[t]-r;
                    if(d<0) d+=M;
                    Bits hit=possible[q][d]&pending;
                    pending-=hit;
                    while(hit) {
                        int p=indexof(hit);
                        (*dst)[p][q]=c+(p!=x[t-2]);
                        hit^=ONE<<p;
                    }
                }
            }
        }
        swap(src,dst);
    }
    int best=M;
    for(int p=0;p<M;p++) for(int q=0;q<M;q++) best=min(best,(*src)[p][q]);
    return best;
}

int main(){
    int s=-1,swap,n;
    while(cin>>swap>>n){
        assert(n>2 && n<M);
        if(s!=swap){
            string a="CORPUSHERMETICUM",b="HERMETICMUSEUM";
            if(swap) std::swap(a,b);
            setup(a,b);
            s=swap;
        }
        Vec x(n),y(n);
        for(int& v:x) cin>>v;
        for(int& v:y) cin>>v;
        int f=prefix(x,y),g=suffix(x,y);
        assert(f==g);
        cout<<f;
        for(bool X:{true,false}){
            const auto &h=X?x:y;
            int bad=0, disjoint=0,last=-1;
            for(int t=2;t<n;t++){
                int d=(y[t]+M-x[t])%M;
                if((shifts[h[t-1]][h[t-2]]>>d)&1) continue;
                bad++;
                if(t-2>last){last=t; disjoint++;}
            }
            if(X) assert(disjoint<=f && (bad==0)==(f==0));
            cout<<' '<<bad<<' '<<disjoint;
        }
        cout<<'\n';
    }
}
