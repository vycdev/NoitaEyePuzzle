#include <cassert>
#include <vector>
#include <iostream>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],add[2],mult[2];
vector<int> w[9];
int value(int a,int b){
    int d=b%p;
    return d?(a*iv[d])%p:p;
}
struct Inv{
    int a=1,b=0,c=0,d=1;
    Inv(int j,int r){
        // Append inverse [[0,C],[1,-x-B]] on right.
        int n=w[j].size();
        for(int i=0;i<n;i++){
            int t=i&1,k=2*p-w[j][r?n-1-i:i]-add[t];
            int y=(mult[t]*a+k*b)%p,z=(mult[t]*c+k*d)%p;
            a=b;c=d;b=y;d=z;
        }
    }
    int start(int y)const{return y==p?value(a,c):value(a*y+b,c*y+d);}
};
int finish(int j,int r,int x){
    int n=w[j].size();
    for(int i=0;i<n;i++){
        int t=i%2;
        if(!x)x=p;
        else x=(add[t]+w[j][r?n-1-i:i]+(x==p?0:iv[x]*mult[t]))%p;
    }
    return x;
}
int main(){
    for(int i=1;i<p;i++)for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    vector<int> odd,even;
    for(int j=8;j>=0;j--){
        int n;cin>>n;assert(cin&&n>0);
        auto &s=w[8-j];
        s.resize(n);for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}
        (n%2?odd:even).push_back(8-j);
    }
    assert(odd.size()==4&&even.size()==5);
    for(int r=0;r<=1;r++){
        long long checks=0,agree=0,full=0;
        for(int u=0;u<p*(p-1);u++)for(int v=0;v<p*(p-1);v++){
            add[0]=v%p;add[1]=u%p;
            mult[0]=v/p+1;mult[1]=u/p+1;
            Inv q(odd[3],r),t(odd[2],r);
            for(int y=0;y<=p;y++){
                checks++;
                int x=q.start(y);
                if(x!=t.start(y))continue;
                agree++;
                if(finish(odd[1],r,x)!=y||finish(odd[0],r,x)!=y)continue;
                int z=finish(even[4],r,x);
                bool same=true;
                for(int j=3;j>=0;j--)if(finish(even[j],r,x)!=z){same=false;break;}
                if(same){
                    full++;
                    cout<<"match "<<r<<" "<<add[0]<<" "<<mult[0]<<" "<<add[1]<<" "<<mult[1]<<" "<<x<<" "<<z<<" "<<y<<"\n";
                }
            }
        }
        cout<<"checked "<<r<<" "<<checks<<" "<<agree<<" "<<full<<"\n";
    }
}
