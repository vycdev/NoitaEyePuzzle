// Maximum directed cut via vector relaxation, integer upper certificates,
// and a binary tree on relations between pairs of signs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int N=84,K=10,scale=1000000;
using Vec=array<double,K>;
using Row=array<int,N>;
using Mat=array<Row,N>;
using Basis=array<Vec,N>;
using Wide=long long;
mt19937_64 rnd;
double noise(){return double(rnd()>>11)/4503599627370496.-1;}
double dot(const Vec& a,const Vec& b){
    return inner_product(a.begin(),a.end(),b.begin(),0.);
}
struct Node{
    int n;
    Mat a;
    Row map; // signed 1-based representatives of original spins
    Basis v;
    void merge(int i,int j,int sign){
        assert(i<j);
        a[i][i]+=a[j][j]+2*sign*a[i][j];
        for(int k=0;k<n;k++)if(k!=i&&k!=j){
            a[i][k]+=sign*a[j][k];a[k][i]=a[i][k];
        }
        for(int& t:map){
            if(abs(t)==j+1) t=(t>0?1:-1)*sign*(i+1);
            else if(abs(t)==n) t=(t>0?1:-1)*(j+1);
        }
        --n;
        if(j!=n){
            a[j][j]=a[n][n];
            for(int k=0;k<n;k++)if(k!=j) a[k][j]=a[j][k]=a[n][k];
            v[j]=v[n];
        }
    }
};
int inc,total,original,branches,leaves,limit;
Row witness;
vector<Row> proof;
vector<int> lens;
void roundpoint(const Node& p,Vec axis){
    Row s{};
    for(int i=0;i<p.n;i++) s[i]=dot(p.v[i],axis)>=0?1:-1;
    Row field{};
    int val=0;
    for(int i=0;i<p.n;i++){
        for(int j=0;j<p.n;j++) if(i!=j) field[i]+=p.a[i][j]*s[j];
        val+=s[i]*field[i]+p.a[i][i];
    }
    while(true){
        int k=-1,gain=0;
        for(int i=0;i<p.n;i++)if(-s[i]*field[i]>gain){
            gain=-s[i]*field[i];k=i;
        }
        if(k<0)break;
        s[k]*=-1;
        val+=4*gain;
        for(int j=0;j<p.n;j++)if(j!=k)field[j]+=2*p.a[j][k]*s[k];
    }
    assert((val+2*total)%8==0);
    int score=(val+2*total)/8;
    if(score>inc){
        inc=score;
        for(int k=0;k<original;k++){
            int t=p.map[k];
            witness[k]=(t>0?1:-1)*s[abs(t)-1];
        }
    }
}
bool certify(const Node& p,const Row& diag){
    // After division toward zero, every off-diagonal error is below one
    // integer unit. Subtract n units from each remaining diagonal.
    Wide r[N][N];
    int n=p.n;
    for(int i=0;i<n;++i)for(int j=0;j<=i;++j)
        r[i][j]=(i==j?diag[i]:0)-Wide(scale)*p.a[i][j];
    for(int k=0;k<n;k++){
        if(r[k][k]<=0)return false;
        for(int i=k+1;i<n;i++){
            if(abs(r[i][k])>2000000000LL)return false;
            for(int j=k+1;j<=i;j++)r[i][j]-=r[i][k]*r[j][k]/r[k][k];
            r[i][i]-=n;
        }
    }
    return true;
}
bool visit(Node& p,int depth){
    if(branches>=limit)return false;
    int n=p.n;
    array<vector<pair<int,int>>,N> adj;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)
        if(i!=j&&p.a[i][j])adj[i].emplace_back(j,p.a[i][j]);
    double prev=-1e30;
    Row lambda{};
    for(int pass=0;pass<(depth?100:350);++pass){
        double obj=0;
        for(int i=0;i<n;++i){
            Vec y{};
            for(auto [j,w]:adj[i])for(int d=0;d<K;d++)y[d]+=p.v[j][d]*w;
            double norm=sqrt(dot(y,y));
            if(norm>1e-10)for(int d=0;d<K;d++)p.v[i][d]=y[d]/norm;
            obj+=norm+p.a[i][i];
            lambda[i]=lround((norm+p.a[i][i])*scale);
        }
        if(pass>=15&&abs(obj-prev)<1e-6)break;
        prev=obj;
    }
    roundpoint(p,p.v[0]);
    for(int j=0;j<(depth?4:500);j++){
        Vec z;
        for(auto& d:z)d=noise();
        roundpoint(p,z);
    }
    Wide slack=Wide(scale)*(8*(inc+1)-2*total)-1-accumulate(lambda.begin(),lambda.begin()+n,0LL);
    if(slack>0){
        Row cert=lambda;
        for(int i=0;i<n;i++)cert[i]+=slack/n;
        if(certify(p,cert)){
            lens.push_back(n);proof.push_back(cert);leaves++;return true;
        }
    }
    assert(n>=2);
    double best=-1;
    int u=0,v=1;
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){
        double score=(1-abs(dot(p.v[i],p.v[j])))*
            (1+abs(p.a[i][j]))*(1+min(adj[i].size(),adj[j].size()));
        if(score>best){best=score;u=i;v=j;}
    }
    lens.push_back(-2);proof.push_back(Row{u,v});
    branches++;
    for(int s:{1,-1}){
        Node q=p;q.merge(u,v,s);
        if(!visit(q,depth+1))return false;
    }
    return true;
}
int main(){
    int m;
    while(cin>>original>>m>>limit){
        Node p{};
        p.n=original;total=0;inc=-1;branches=leaves=0;
        proof.clear();lens.clear();
        for(int k=0;k<m;k++){
            int i,j,w;cin>>i>>j>>w;
            assert(i>0&&i!=j&&j>0);
            p.a[i][j]-=w;p.a[j][i]-=w;
            p.a[0][i]+=w;p.a[i][0]+=w;
            p.a[0][j]-=w;p.a[j][0]-=w;
            total+=w;
        }
        for(int i=0;i<original;i++){
            p.map[i]=i+1;
            for(auto& d:p.v[i])d=noise();
            double len=sqrt(dot(p.v[i],p.v[i]));
            for(auto& d:p.v[i])d/=len;
        }
        bool done=visit(p,0);
        cout<<done<<' '<<inc<<' '<<branches<<' '<<leaves<<' ';
        for(int k=1;k<original;k++) cout<<(witness[k]==witness[0]);
        cout<<'\n';
        if(done){
            for(int k=0;k<(int)proof.size();k++){
                int len=lens[k];
                cout<<len;
                for(int i=0;i<abs(len);i++)cout<<' '<<proof[k][i];
                cout<<'\n';
            }
        }
        cout<<flush;
    }
}
