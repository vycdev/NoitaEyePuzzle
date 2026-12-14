// Independent irreducible-pencil recount. Use conjugate complex arithmetic
// on output vectors instead of polynomial roots or forward transitions.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
using namespace std;
constexpr int q=83;
struct Z{
    int r,i;
    int norm() const{return (r*r+i*i)%q;}
    Z bar() const{return {r,(q-i)%q};}
    Z operator*(Z t)const{return {(q*q+r*t.r-i*t.i)%q,(r*t.i+i*t.r)%q};}
    Z operator-(Z t)const{return {(q+r-t.r)%q,(q+i-t.i)%q};}
    Z operator+(Z t)const{return {(r+t.r)%q,(i+t.i)%q};}
    bool same(Z t)const{return (r*t.i)%q==(i*t.r)%q;}
};
struct Undo{
    int a,b,c,d;
    Z operator()(Z z)const{return {(a*z.r+b*z.i)%q,(c*z.r+d*z.i)%q};}
};
vector<int>w[9];
Z line(int k){return k==q?Z{0,1}:Z{1,k};}
int main(){
    for(auto &s:w){
        int n;cin>>n;assert(cin&&n>0);s.resize(n);
        for(int &x:s){cin>>x;assert(cin&&x>=0&&x<q);}
        reverse(s.begin(),s.end());
    }
    vector<Z> reps;
    bool seen[q]={};
    for(int i=0;i<q;i++)for(int j=0;j<q;j++){
        Z z{i,j};
        if(!seen[z.norm()]){reps.push_back(z);seen[z.norm()]=true;}
    }
    assert(reps.size()==q);
    long long counts[9]={};
    for(int e=q/2+1;e<q;e++)for(int d=0;d<q;d++){
        Z f[q];
        for(int x=0;x<q;x++)f[x]=Z{(1+d*x)%q,e*x%q}.bar();
        for(int k=-1;k<=q;k++){
            Z u=k<0?Z{0,0}:line(k);
            for(Z v:reps){
                if(u.norm()==v.norm())continue;
                if(k<0&&v.norm()!=1&&v.norm()!=2)continue; // 2 nonsquare
                Undo tab[q];
                for(int x=0;x<q;x++){
                    // A^{-1} z proportional to bar(u)z - v bar(z)
                    Z l=u.bar()*f[x],m=v*f[x].bar();
                    Z a=l-m,b=(l+m)*Z{0,1};
                    tab[x]={a.r,b.r,a.i,b.i};
                }
                Z a[2],b[2];
                for(int j=0;j<2;j++){
                    a[j]={1,0};b[j]={0,1};
                    for(int x:w[j]){a[j]=tab[x](a[j]);b[j]=tab[x](b[j]);}
                }
                counts[0]+=q+1;
                for(int t=0;t<=q;t++){
                    Z y=line(t);
                    Z h=a[0]*Z{y.r,0}+b[0]*Z{y.i,0};
                    Z other=a[1]*Z{y.r,0}+b[1]*Z{y.i,0};
                    if(!h.same(other))continue;
                    counts[1]++;
                    for(int j=2;j<9;j++){
                        Z z=y;
                        for(int x:w[j])z=tab[x](z);
                        if(!h.same(z))break;
                        counts[j]++;
                    }
                }
            }
        }
    }
    for(auto c:counts)cout<<c<<" ";
    cout<<"\n";
}
