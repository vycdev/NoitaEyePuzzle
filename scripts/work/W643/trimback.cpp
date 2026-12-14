// Sweep right cuts and extend to the left. Intersect inverse maps in pairs.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],root[p];
struct Undo{
    int a=1,b=0,c=0,d=1;
    void prepend(int x,int b0,int c0){
        int u=(a+c*(2*p-x-b0))%p,v=(b+d*(2*p-x-b0))%p;
        a=c*c0%p;b=d*c0%p;c=u;d=v;
    }
};
struct Tally{
    long long sizes[10]={},first[10]={};
    void add(Undo *m){
        // For each finish and panel count later panels agreeing, skipping
        // panels known to have an earlier member of their equivalence class.
        unsigned char n[p+1][9]={};
        int marked[p+1]={};
        int touched[p+1],nt=0;
        for(int i=0;i<8;i++)for(int j=i+1;j<9;j++){
            auto meet=[&](int t){
                if(!marked[t])touched[nt++]=t;
                n[t][i]++;
                marked[t]|=1<<j;
            };
            const auto &u=m[i],&v=m[j];
            int a=(u.a*v.c+p*p-u.c*v.a)%p;
            int b=(u.b*v.c+u.a*v.d+2*p*p-u.d*v.a-u.c*v.b)%p;
            int c=(u.b*v.d+p*p-u.d*v.b)%p;
            if(a==0){
                meet(p);
                if(b)meet((p-c)*iv[b]%p);
                else if(!c)for(int t=0;t<p;t++)meet(t);
            }else{
                int s=root[(b*b+4*p*p-4*a*c)%p];
                if(s==-1)continue;
                int z=iv[(2*a)%p];
                meet((p+s-b)*z%p);
                if(s)meet((2*p-s-b)*z%p);
            }
        }
        sizes[1]+=9*(p+1-nt);first[1]+=p+1-nt;
        for(int l=0;l<nt;l++){
            int y=touched[l];first[1+n[y][0]]++;
            for(int j=0;j<9;j++)if(!(marked[y]&(1<<j)))sizes[1+n[y][j]]++;
        }
    }
};
int main(){
    vector<int>s[9];
    int cut=100000;
    for(auto &w:s){
        int n;cin>>n;assert(cin&&n>0);cut=min(cut,n-1);
        w.resize(n);for(int &x:w){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    fill(root,root+p,-1);
    for(int i=0;i<p;i++){
        root[i*i%p]=i;
        for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    }
    Tally q[2][2];
    for(int c=1;c<p;c++)for(int b=0;b<p;b++)for(int r=0;r<=cut;r++){
        Undo m[9];
        for(int j=0;j<9;j++)for(int t=int(s[j].size())-1-r;t>cut-r;t--)m[j].prepend(s[j][t],b,c);
        for(int l=cut-r;l>=0;l--){
            for(int j=0;j<9;j++)m[j].prepend(s[j][l],b,c);
            q[root[c]>=0][!!(l+r)].add(m);
        }
    }
    for(int k=0;k<2;k++)for(int a=0;a<2;a++){
        cout<<k<<" "<<a<<" "<<cut<<" "<<p;
        for(int i=1;i<=9;i++)cout<<" "<<q[k][a].first[i];
        for(int i=1;i<=9;i++)cout<<" "<<q[k][a].sizes[i];
        cout<<"\n";
    }
}
