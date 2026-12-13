// Rank counts for all h-linear total-degree-three recursions, over odd primes.
#include <iostream>
#include <cassert>
#include <array>
#include <vector>
#include <algorithm>
using namespace std;
using Row=array<int,5>;
using Packet=array<vector<int>,9>;
int q,inv[83];
int md(int v){return (v%q+q)%q;}
int rankof(array<Row,9> m,int cols){
    int r=0;
    for(int c=0;c<cols;c++){
        int i=r;
        while(i<9 && m[i][c]==0)i++;
        if(i==9)continue;
        swap(m[r],m[i]);
        for(int j=r+1;j<9;j++){
            int t=m[j][c]*inv[m[r][c]]%q;
            for(int k=c;k<cols;k++)m[j][k]=md(m[j][k]-t*m[r][k]);
        }
        r++;
    }
    return r;
}
using Dist=array<long long,6>;
struct Acc {
    Dist count[2]={},legal[2]={};
    void add(bool variable,int rank,bool constant_in_kernel){
        int dim=4-rank;
        count[variable][dim]++;
        if(dim>0 && (variable || dim>int(constant_in_kernel)))legal[variable][dim]++;
    }
    void show(){
        for(auto a:{count,legal})for(int v=0;v<=1;v++)for(int d=0;d<=4;d++)cout<<a[v][d]<<' ';
        cout<<endl;
    }
};
void forward(const Packet &p,Acc &ans){
    for(int a=0;a<q;a++)for(int b=0;b<q;b++)for(int c=0;c<q;c++){
        int g[83],i=0;
        for(;i<q;i++){
            g[i]=((a*i+b)*i+c)%q;
            if(!g[i])break;
        }
        if(i<q)continue;
        array<Row,9> m={};
        bool constant=true;
        for(int j=0;j<9;j++){
            auto &v=m[j];
            for(int x:p[j]){
                int t=g[x];
                v[0]=(v[0]*t+1)%q;
                v[1]=(v[1]*t+x)%q;
                v[2]=(v[2]*t+x*x)%q;
                v[3]=(v[3]*t+x*x*x)%q;
            }
            if(j){
                for(int k=0;k<4;k++)v[k]=md(v[k]-m[0][k]);
                constant&=!v[0];
            }
        }
        m[0]={};
        ans.add(a!=0,rankof(m,4),constant);
    }
}
// Independent enumeration via a((x-z)^2-t) with t nonsquare, or constant.
// Use h_old=(h_new - V(x))/G(x), columns in descending degree then end.
void backward(const Packet &p,Acc &ans){
    bool square[83]={};
    for(int i=0;i<q;i++)square[i*i%q]=true;
    for(int a=1;a<q;a++)for(int t=-1;t<q;t++){
        if(t>=0 && square[t])continue;
        for(int z=0;z<(t<0?1:q);z++){
            int coeff[83][5];
            for(int x=0;x<q;x++){
                int u=t<0?a:md(a*((x-z)*(x-z)-t));
                assert(u>0);
                coeff[x][4]=inv[u];
                coeff[x][3]=q-inv[u];
                for(int i=2;i>=0;i--)coeff[x][i]=coeff[x][i+1]*x%q;
            }
            Row basis[5]={};
            int r=0,ratio=-1;
            bool constant=true;
            for(auto &s:p){
                Row v={0,0,0,0,1};
                for(auto it=s.rbegin();it!=s.rend();it++){
                    auto f=coeff[*it];
                    for(int i=0;i<4;i++)v[i]=(v[i]*f[4]+f[i])%q;
                    v[4]=v[4]*f[4]%q;
                }
                int y=md(-v[3]*inv[v[4]]);
                if(ratio<0)ratio=y;
                constant&=y==ratio;
                for(int i=4;i>=0;i--)if(v[i]){
                    if(basis[i][i]){
                        int k=v[i];
                        for(int j=0;j<=i;j++)v[j]=md(v[j]-k*basis[i][j]);
                    }else{
                        for(int j=0;j<=i;j++)basis[i][j]=v[j]*inv[v[i]]%q;
                        ++r;
                        break;
                    }
                }
            }
            ans.add(t>=0,r-1,constant);
        }
    }
}
int main(){
    while(cin>>q){
        assert(q<=83);
        for(int a=1;a<q;a++)for(int b=1;b<q;b++)if(a*b%q==1)inv[a]=b;
        Packet p;
        for(auto &s:p){
            int n;cin>>n;
            s.resize(n);
            for(auto &x:s){cin>>x;assert(0<=x && x<q);}
        }
        Acc f,b;
        forward(p,f);
        backward(p,b);
        f.show();
        b.show();
    }
}
