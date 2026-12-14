// Sweep left cuts and advance the right end. Histograms via direct buckets.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],quotient_table[p][p];
bool square[p];
vector<int> s[9];
struct Map{
    int a=1,b=0,c=0,d=1;
    void append(int u,int v){
        int l=(a*u+v*c)%p,k=(b*u+v*d)%p;
        c=a;d=b;a=l;b=k;
    }
    int apply(int h)const{return h==p?quotient_table[a][c]:quotient_table[(a*h+b)%p][(c*h+d)%p];}
};
struct Stats{
    long long all[10]={},first[10]={};
    int best=0,anchor=0;
    void emit(int k,int a,int b,int c){
        cout<<k<<" "<<a<<" "<<b<<" "<<c;
        for(int i=1;i<=9;i++)cout<<" "<<first[i];
        for(int i=1;i<=9;i++)cout<<" "<<all[i];
        cout<<"\n";
    }
};
int main(){
    int cut=100000;
    for(auto &w:s){
        int n;cin>>n;assert(cin&&n>0);cut=min(cut,n-1);
        w.resize(n);for(int &x:w){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    for(int i=1;i<p;i++){
        square[i*i%p]=true;
        for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    }
    for(int i=0;i<p;i++)for(int j=0;j<p;j++)quotient_table[i][j]=j?i*iv[j]%p:p;
    Stats totals[2][2];
    for(int b=0;b<p;b++)for(int c=1;c<p;c++){
        int k=square[c];
        for(int l=0;l<=cut;l++){
            Map m[9];
            for(int j=0;j<9;j++)
                for(int t=l;t<int(s[j].size())-cut+l-1;t++)m[j].append(s[j][t]+b,c);
            for(int r=cut-l;r>=0;r--){
                Stats &q=totals[k][!!(l+r)];
                for(int j=0;j<9;j++)m[j].append(s[j][s[j].size()-1-r]+b,c);
                int freq[p+1]={},y[9];
                for(int h=0;h<=p;h++){
                    for(int j=0;j<9;j++){y[j]=m[j].apply(h);freq[y[j]]++;}
                    int anchored=freq[y[0]];
                    q.first[anchored]++;
                    for(int j=0;j<9;j++){
                        int n=freq[y[j]];
                        if(n){
                            q.all[n]++;
                            if(n>q.best||(j==0&&n>q.anchor)||n==9){
                                cout<<"best "<<l<<" "<<r<<" "<<b<<" "<<c<<" "<<h<<" "<<y[j]<<" "<<n<<" "<<(j==0)<<"\n";
                                q.best=max(q.best,n);
                                if(!j)q.anchor=max(q.anchor,n);
                            }
                            freq[y[j]]=0;
                        }
                    }
                }
            }
        }
    }
    for(int k=0;k<2;k++)for(int a=0;a<2;a++)totals[k][a].emit(k,a,cut,p);
}
