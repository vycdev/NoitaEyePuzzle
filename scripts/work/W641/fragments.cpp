// Bound local source support under free incoming state and title phases.
// The output consists of lengths only.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int M=83;
using Row=vector<int>;
using Matrix=array<array<unsigned char,M>,M>;

void check(const Row& end,const Row& begin){
    int n=end.size(),j=0;
    for(int i=0;i<n;++i){
        while(j<n && j-end[j]+1<=i) ++j;
        assert(begin[i]==j-i);
    }
}

void bound(const Row& y,const Row& a,const Row& b,const Row& S,Row& X,Row& Y){
    int n=y.size();
    bool ok[M]={};
    for(int c:S) ok[c]=true;
    Matrix A,B;
    Matrix *old=&A,*cur=&B;
    Row L(n,2),R(n,2),D(n,2),E(n,2);
    L[n-1]=D[n-1]=R[0]=E[0]=1;
    for(int p:S) for(int q:S) A[p][q]=2;
    // At i, p and q are the first two source values. All incoming
    // histories are free. The first constrained equation is at i+2.
    for(int i=n-3;i>=0;i--){
        int t=i+2;
        int maximum=2;
        for(int p:S){
            int d=y[t]+52*M-a[t]*p;
            for(int q:S) {
                int r=(d-b[t]*q)%M;
                int len=ok[r]?1+(*old)[q][r]:2;
                (*cur)[p][q]=len;
                maximum=max(maximum,len);
            }
        }
        L[i]=maximum;
        int x=(y[t]+52*M-a[t]*y[i]-b[t]*y[i+1])%M;
        if(ok[x]) D[i]=1+D[i+1];
        swap(old,cur);
    }
    // Compute longest fragments ending at t by inverse substitution.
    for(int q:S) for(int r:S) (*old)[q][r]=2;
    for(int t=2;t<n;t++){
        int inv=1;
        while((a[t]*inv)%M!=1) ++inv;
        int maximum=2;
        for(int q:S){
            int base=inv*(y[t]+M*27-b[t]*q);
            for(int r:S){
                int p=(base-r*inv)%M;
                int len=ok[p]?1+(*old)[p][q]:2;
                (*cur)[q][r]=len;
                maximum=max(maximum,len);
            }
        }
        R[t]=maximum;
        if(ok[((y[t]-a[t]*y[t-2]-b[t]*y[t-1])%M+M)%M]) E[t]=E[t-1]+1;
        swap(old,cur);
    }
    check(R,L);
    check(E,D);
    for(int i=0;i<n;++i){
        X[i]=max(X[i],L[i]);
        Y[i]=max(Y[i],D[i]);
    }
}

vector<Row> rotations(string s,int n){
    vector<Row> out;
    for(int d:{1,-1}) for(int i=0;i<(int)s.size();i++){
        Row r;
        for(int t=0;t<n;t++) r.push_back(s[(i+t*(int(s.size())+d))%s.size()]-64);
        out.push_back(r);
    }
    return out;
}

int main(){
    int n,m;
    while(cin>>n>>m){
        Row y(n),S(m),X(n),Y(n);
        for(auto& c:y) cin>>c;
        for(auto& c:S) cin>>c;
        auto left=rotations("CORPUSHERMETICUM",n),right=rotations("HERMETICMUSEUM",n);
        for(auto& a:left) for(auto& b:right){
            bound(y,a,b,S,X,Y);
            bound(y,b,a,S,X,Y);
        }
        for(auto &r:{X,Y}) {
            for(int v:r) cout<<v<<' ';
            cout<<'\n';
        }
    }
}
