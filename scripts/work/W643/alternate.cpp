#include <cassert>
#include <array>
#include <vector>
#include <algorithm>
#include <iostream>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],root[p],B[2],C[2];
vector<int> w[9];
struct Map{
    int a=1,b=0,c=0,d=1;
    int operator()(int h)const{
        int u=h==p?a:a*h+b,v=h==p?c:(c*h+d)%p;
        if(!v){assert(u%p);return p;}
        return u*iv[v]%p;
    }
};
Map compose(int j){
    Map q;
    int k=0;
    for(int x:w[j]){
        int z=x+B[k];
        q={(z*q.a+C[k]*q.c)%p,(z*q.b+C[k]*q.d)%p,q.a,q.b};
        k^=1;
    }
    return q;
}
int roots(Map u,Map v,int *out){
    int a=(u.a*v.c+p*p-u.c*v.a)%p;
    int b=(u.b*v.c+u.a*v.d+2*p*p-u.d*v.a-u.c*v.b)%p;
    int c=(u.b*v.d+p*p-u.d*v.b)%p;
    int n=0;
    if(!a){
        out[n++]=p;
        if(b)out[n++]=(p-c)*iv[b]%p;
        else if(!c)for(int i=0;i<p;i++)out[n++]=i;
    }else{
        int r=root[(b*b+4*p*p-4*a*c)%p];
        if(r>=0){
            int k=iv[2*a%p];
            out[n++]=(p-b+r)*k%p;
            if(r)out[n++]=(2*p-b-r)*k%p;
        }
    }
    return n;
}
int next66(int y,int k){
    return y?((66%p)+B[k]+(y==p?0:C[k]*iv[y]))%p:p;
}
bool ok(int y,int z){return y==z||(y&&z&&y!=p&&z!=p);}
int main(){
    fill(root,root+p,-1);
    for(int i=0;i<p;i++){
        root[i*i%p]=i;
        for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    }
    vector<int> groups[2];
    for(int j=0;j<9;j++){
        int n;cin>>n;assert(cin&&n>0);
        groups[n%2].push_back(j);w[j].resize(n);
        for(int &x:w[j]){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    assert(groups[0].size()==5&&groups[1].size()==4);
    vector<int> order=groups[0];
    order.insert(order.end(),groups[1].begin(),groups[1].end());
    for(int rev=0;rev<2;rev++){
        long long hist[10]={};
        if(rev)for(auto &s:w)reverse(s.begin(),s.end());
        for(B[0]=0;B[0]<p;B[0]++)for(C[0]=1;C[0]<p;C[0]++)
        for(B[1]=0;B[1]<p;B[1]++)for(C[1]=1;C[1]<p;C[1]++){
            int h[p+1];
            Map ev=compose(order[0]),od;
            int n=roots(ev,compose(order[1]),h);
            hist[0]+=p+1;hist[1]+=n;
            for(int j=2;j<9&&n;j++){
                Map v=compose(order[j]);
                if(j==5)od=v;
                else{
                    Map u=j<5?ev:od;
                    int l=0;
                    for(int i=0;i<n;i++)if(u(h[i])==v(h[i]))h[l++]=h[i];
                    n=l;
                }
                hist[j]+=n;
            }
            for(int i=0;i<n;i++){
                int y=ev(h[i]),z=od(h[i]);
                bool payload=ok(y,z);
                bool body=rev?ok(next66(y,0),next66(z,1)):payload;
                hist[9]+=payload;
                cout<<"pair "<<rev<<" "<<B[0]<<" "<<C[0]<<" "<<B[1]<<" "<<C[1]<<" "<<h[i]<<" "<<y<<" "<<z<<" "<<payload<<" "<<body<<"\n";
            }
        }
        cout<<"prefix "<<rev;
        for(auto n:hist)cout<<" "<<n;
        cout<<"\n";
    }
}
