// Unit-cost edit distance to every eligible same-length emission.
// Cost at (j,i) after j source ticks and i observed ranks. Both directions.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Row=vector<int>;
using Bits=unsigned __int128;
constexpr int M=83,INF=500;
constexpr Bits ONE=1,ALL=(ONE<<83)-1;
using Line=array<int,M>;
using Matrix=array<Line,M>;
using Images=array<array<Bits,M>,M>;
int n,bound;
Row y,u,v,S;
bool good[M],X;
Matrix absent;
int first_bit(Bits hit){
    unsigned long long low=hit;
    return low?__builtin_ctzll(low):64+__builtin_ctzll((unsigned long long)(hit>>64));
}

// For each input rank i, images[i] is the set of output indices it can reach.
// Recover column minima by assigning each output once, in increasing cost.
void project(const Line& weights,const array<Bits,M>& images,Line& out) {
    Bits pending=ALL;
    int lo=*min_element(weights.begin(),weights.end());
    if(lo>bound) {out.fill(INF);return;}
    Bits groups[140];
    fill(groups,groups+bound+1,0);
    for(int r=0;r<M;r++) if(weights[r]<=bound) groups[weights[r]]|=images[r];
    for(int c=lo;c<=bound && pending;c++){
        Bits hits=groups[c]&pending;
        pending^=hits;
        while(hits){
            out[first_bit(hits)]=c;
            hits&=hits-1;
        }
    }
    while(pending) {
        out[first_bit(pending)]=INF;
        pending&=pending-1;
    }
}

int forward(){
    int band=bound/2;
    vector<Matrix> prev(n+1,absent),cur(n+1,absent);
    for(int i=0;i<=band;i++) prev[i][66][66]=i;
    for(int j=1;j<=n;j++){
        int a=u[j-1],b=v[j-1],inv=1;
        while(inv*a%M!=1) ++inv;
        Images emit;
        if(!X){
            Bits palette=0;
            for(int x:S) palette|=ONE<<x;
            for(int q=0;q<M;q++) for(int p=0;p<M;p++){
                int shift=(a*p+b*q)%M;
                emit[q][p]=((palette<<shift)&ALL)|(palette>>(83-shift));
            }
        }
        int lower=max(0,j-band),upper=min(n,j+band);
        for(int i=lower;i<=upper;i++){
            const Matrix& diag=i?prev[i-1]:absent;
            const Matrix& generated=i<j+band?prev[i]:absent;
            const Matrix& observed=i>lower?cur[i-1]:absent;
            Matrix& dst=cur[i];
            if(X){
                dst=absent;
                for(int q=0;q<M;q++) if((j==1&&q==66)||(j>1&&good[q])){
                    int best=INF;
                    for(int p=0;p<M;p++) best=min({best,diag[p][q]+1,generated[p][q]+1});
                    int c=i?y[i-1]:0;
                    for(int r:S){
                        int p=inv*(c+M*28-b*q-r)%M;
                        dst[q][r]=min({best,diag[p][q],observed[q][r]+1});
                    }
                }
            }else{
                for(int q=0;q<M;q++){
                    Line weight;
                    for(int p=0;p<M;p++)
                        weight[p]=min(diag[p][q],generated[p][q])+1;
                    project(weight,emit[q],dst[q]);
                    for(int r=0;r<M;r++) dst[q][r]=min(dst[q][r],observed[q][r]+1);
                    if(i){
                        int r=y[i-1];
                        for(int x:S){
                            int p=inv*(r+M*28-b*q-x)%M;
                            dst[q][r]=min(dst[q][r],diag[p][q]);
                        }
                    }
                }
            }
        }
        prev.swap(cur);
    }
    int answer=INF;
    for(auto& row:prev[n]) answer=min(answer,*min_element(row.begin(),row.end()));
    return answer;
}

int reverse_cost(){
    // Suffix states are transposed. After generating a rank r the new
    // state is indexed as (r,q). Include both boundary and terminal costs.
    int band=bound/2;
    vector<Matrix> tail(n+1,absent),head(n+1,absent);
    for(int i=n-band;i<=n;i++) for(auto& row:tail[i]) row.fill(n-i);
    for(int j=n-1;j>=0;j--){
        Images back{};
        if(!X) for(int q=0;q<M;q++) for(int p=0;p<M;p++) for(int x:S){
            int r=(x+p*u[j]+q*v[j])%M;
            back[q][r]|=ONE<<p;
        }
        int lower=max(0,j-band),upper=min(n,j+band);
        for(int i=upper;i>=lower;i--){
            const auto& consume=i<n?tail[i+1]:absent;
            const auto& skip=i>j-band?tail[i]:absent;
            const auto& extra=i<upper?head[i+1]:absent;
            auto& target=head[i];
            int symbol=i<n?y[i]:-1;
            if(X){
                target=absent;
                for(int q=0;q<M;q++) if(j==0?q==66:good[q]){
                    int cheapest=INF;
                    for(int r:S) cheapest=min(cheapest,min(consume[r][q],skip[r][q])+1);
                    for(int p=0;p<M;p++) if(j<2?p==66:good[p]){
                        int r=(symbol+M*53-p*u[j]-q*v[j])%M;
                        int d=min(extra[q][p]+1,cheapest);
                        if(good[r]) d=min(d,consume[r][q]);
                        target[q][p]=d;
                    }
                }
            }else{
                for(int q=0;q<M;q++){
                    Line weight;
                    for(int r=0;r<M;r++) weight[r]=min(consume[r][q]+(r!=symbol),skip[r][q]+1);
                    project(weight,back[q],target[q]);
                    for(int p=0;p<M;p++) target[q][p]=min(extra[q][p]+1,target[q][p]);
                }
            }
        }
        head.swap(tail);
    }
    return tail[0][66][66];
}
int main(){
    for(auto& row:absent) row.fill(INF);
    int m;
    while(cin>>n>>m>>X>>bound){
        assert(bound<=n && n<140);
        y.resize(n);u.resize(n);v.resize(n);S.resize(m);
        for(auto row:{&y,&u,&v,&S}) for(int& z:*row) cin>>z;
        fill(good,good+M,false);
        for(int x:S) good[x]=true;
        int a=forward(),b=reverse_cost();
        assert(a==b && a<=bound);
        cout<<a<<'\n';
    }
}
