#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Row=array<unsigned char,83>;
using Packet=array<vector<int>,9>;
using Wide=long long;
struct Cell{
    int anchor=0,high=0,count=0;
};
struct Scan{
    int p,m;
    Cell cells[100][100]={};
    Wide e[9]={},groups[9]={},arms[9]={},summary[9]={};
    int best=0;
    array<int,5> witness={};
    void add(int l,int r,int a,int b,const Row* col[9]){
        Cell &C=cells[l][r];
        int n[83]={};
        for(int i=0;i<p;i++){
            int y[9];
            for(int j=0;j<9;j++){
                y[j]=(*col[j])[i];
                ++n[y[j]];
            }
            int anchor=n[y[0]];
            e[anchor-1]++;
            C.anchor=max(C.anchor,anchor);
            for(int j=0;j<9;j++){
                int k=n[y[j]];
                if(k){
                    groups[k-1]++;
                    n[y[j]]=0;
                    if(k>C.high){C.high=k;C.count=0;}
                    if(k==C.high)C.count++;
                    if(k>best){
                        best=k;
                        witness={l,r,a,b,i};
                    }
                }
            }
        }
    }
    void show(){
        for(int l=0;l<=m;l++)for(int r=0;l+r<=m;r++){
            Cell C=cells[l][r];
            arms[C.anchor-1]++;
            summary[C.high-1]++;
            cout<<C.anchor<<' '<<C.high<<' '<<C.count<<' ';
        }
        for(auto v:{e,groups,arms,summary})for(int j=0;j<9;j++)cout<<v[j]<<' ';
        for(int x:witness)cout<<x<<' ';
        cout<<endl;
    }
};
int main(){
    int p,m,back,low,high;
    while(cin>>p>>m>>back>>low>>high){
        Scan ans{};
        ans.p=p;ans.m=m;
        Packet packet;
        array<vector<Row>,9> cache;
        for(int j=0;j<9;j++){
            auto &s=packet[j];
            int len;cin>>len;assert(len>=m+2);
            s.resize(len);cache[j].resize(len+1);
            for(int &x:s){cin>>x;assert(0<=x && x<p);}
            if(back)reverse(s.begin(),s.end());
        }
        int root[83]={};
        for(int k=0;k<p;k++)root[k*k*k%p]=k;
        for(int a=low;a<high;a++)for(int b=0;b<p;b++){
            unsigned char f[83][83];
            for(int x=0;x<p;x++)for(int k=0;k<p;k++){
                int t=k*k*k+a*x+b;
                f[x][k]=back ? root[(k+p-(a*x+b)%p)%p] : t%p;
            }
            // Forward holds l fixed, backward holds r fixed.
            for(int cut=0;cut<=m;cut++){
                for(int j=0;j<9;j++){
                    auto &s=packet[j];
                    auto &v=cache[j];
                    for(int i=0;i<p;i++)v[cut][i]=i;
                    for(int z=cut;z<(int)s.size();z++){
                        const auto *g=f[s[z]];
                        for(int i=0;i<p;i++)v[z+1][i]=g[v[z][i]];
                    }
                }
                for(int tail=0;tail+cut<=m;tail++){
                    const Row* col[9];
                    for(int j=0;j<9;j++)col[j]=&cache[j][packet[j].size()-tail];
                    ans.add(back?tail:cut,back?cut:tail,a,b,col);
                }
            }
        }
        ans.show();
    }
}
