// Independent preorder checker. No optimizer state. Every terminal objective
// is rebuilt from the physical occurrences under the path's signed groups.
#include <iostream>
#include <cassert>
#include <array>
#include <vector>
#include <algorithm>
#include <cmath>
using namespace std;
using ll=long long;
constexpr int N=84;
using Groups=array<int,N>;
int n,m,pen,opt;
long long splits,leaves;
vector<array<int,3>> triples;
// Scale by an additional factor of 4. Round off-diagonal quotients to
// nearest, then subtract half a unit per entry for diagonal dominance.
void positive(ll h[][N],int r){
    for(int k=r-1;k>=0;k--){
        ll p=h[k][k];assert(p>0 && p<10000000000LL);
        for(int i=0;i<k;i++)assert(abs(h[i][k])<3000000000LL);
        for(int i=0;i<k;i++){
            for(int j=i;j<k;j++){
                ll u=h[i][k]*h[j][k];
                ll q=(u+(u<0?-p/2:p/2))/p;
                assert(abs(q)<10000000000LL);
                h[i][j]-=q;
            }
            h[i][i]-=(k+1)/2;
        }
    }
}
void read_node(int r,Groups g){
    char kind;cin>>kind;assert(cin);
    if(kind=='B'){
        int a,b,z;cin>>a>>b>>z;
        assert(0<=a && a<b && b<r && abs(z)==1);
        ++splits;
        for(int sign:{z,-z}){
            Groups next=g;
            for(int i=0;i<n;i++){
                int v=g[i],j=abs(v)-1,c=v<0?-1:1;
                if(j==b)next[i]=c*sign*(a+1);
                else if(j==r-1)next[i]=c*(b+1);
            }
            read_node(r-1,next);
        }
        return;
    }
    ++leaves;
    ll h[N][N]={},scale=4000000;
    int offset=2*m-pen*(n%2);
    auto add=[&](int a,int b,int w){
        int i=abs(a)-1,j=abs(b)-1;
        if(i>j)swap(i,j);
        if((a<0)!=(b<0))w=-w;
        if(i==j)offset+=2*w;
        else h[i][j]+=w*scale;
    };
    for(auto e:triples){
        int a=g[e[0]],b=g[e[1]],c=g[e[2]];
        add(a,b,1);add(b,c,1);add(c,a,1);
    }
    if(pen){
        for(int i=0;i<n;i++){
            offset+=pen;
            for(int j=0;j<i;j++)add(g[i],g[j],pen);
        }
    }
    if(kind=='L'){assert(r==1 && offset>=8*opt);return;}
    assert(kind=='D');
    ll slack=(offset-8*(opt-1))*scale;
    for(int i=0;i<r;i++){
        ll d;cin>>d;assert(cin && abs(d)<1000000000);
        h[i][i]=4*d;slack-=4*d;
    }
    assert(slack>=0);
    positive(h,r);
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    cin>>n>>m>>pen>>opt;
    triples.resize(m);
    for(auto &e:triples)cin>>e[0]>>e[1]>>e[2];
    Groups g;
    for(int i=0;i<n;i++)g[i]=i+1;
    read_node(n,g);
    string extra;assert(!(cin>>extra));
    assert(leaves==splits+1);
    cout<<leaves<<" "<<splits<<endl;
}
