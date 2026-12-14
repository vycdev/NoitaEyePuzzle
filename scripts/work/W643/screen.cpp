#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
using namespace std;
constexpr int p=83;
int inv[84],step[83][84];
struct Mat {
    int a=1,b=0,c=0,d=1;
    Mat left(int z) const {return {(z*a+c)%p,(z*b+d)%p,a,b};}
    Mat right(int z) const {return {(a*z+b)%p,a,(c*z+d)%p,c};}
    int apply(int h) const {
        int n=h==p?a:a*h+b, m=h==p?c:(c*h+d)%p;
        if(!m){assert(n%p);return p;}
        return n*inv[m]%p;
    }
};
int main(){
    inv[0]=p;inv[p]=0;
    for(int h=1;h<p;h++)for(int k=1;k<p;k++)if(h*k%p==1)inv[h]=k;
    for(int z=0;z<p;z++)for(int h=0;h<=p;h++)step[z][h]=h?(z+inv[h])%p:p;
    int audit,pa,pb,ph,py;
    while(cin>>audit>>pa>>pb>>ph>>py){
        vector<int> w[9];
        for(auto &s:w){int n;cin>>n;s.resize(n);for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}}
        int hist[10]={},ends[84]={},best=0;
        bool found=false;
        for(int a=1;a<p;a++)for(int b=0;b<p;b++){
            unsigned char y[9][84];
            for(int j=0;j<9;j++){
                Mat m;
                for(int x:w[j])m=m.left((a*x+b)%p);
                assert((m.a*m.d-m.b*m.c+p*p)%p==(w[j].size()%2?82:1));
                for(int h=0;h<=p;h++)y[j][h]=m.apply(h);
                if(audit || (a==pa&&b==pb)){
                    Mat r;
                    for(auto it=w[j].rbegin();it!=w[j].rend();++it)r=r.right((a**it+b)%p);
                    for(int h=0;h<=p;h++){
                        int u=h;
                        for(int x:w[j])u=step[(a*x+b)%p][u];
                        assert(u==y[j][h] && u==r.apply(h));
                    }
                }
            }
            for(int h=0;h<=p;h++){
                int k=1;
                for(int j=1;j<9;j++)k+=y[0][h]==y[j][h];
                hist[k]++;
                best=max(best,k);
                if(k==9){
                    int t=y[0][h];ends[t]++;
                    cout<<a<<" "<<b<<" "<<h<<" "<<t<<" ";
                    found|=(a==pa&&b==pb&&h==ph&&t==py);
                }
            }
        }
        assert(!pa||found);
        for(int k=1;k<=9;k++)cout<<hist[k]<<" ";
        cout<<best<<"\n";
    }
}
