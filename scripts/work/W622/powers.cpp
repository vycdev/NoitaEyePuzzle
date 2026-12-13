#include "walk.hpp"
#include <numeric>
using Counts=array<int,9>;
Counts scan(Panel s,int e,int k,int c){
    Counts count={};
    // Precompute all shifts of the transition. A given bias just
    // rotates the rows indexed by x^k.
    Table t={};
    int digit[83];
    for(int x=0;x<p;x++){
        digit[x]=power(x,k);
        int h0=c*power(x,e)%p;
        for(int d=0;d<p;d++)t[d][x]=(h0+d)%p;
    }
    for(auto &r:s)for(int &x:r)x=digit[x];
    for(int b=0;b<p;b++){
        State u={},v={};
        walk(u,s[0],t);walk(v,s[1],t);
        count[0]+=p;
        for(int i=0;i<p;i++)if(u[i]==v[i]){
            count[1]++;
            for(int j=2;j<9;j++){
                int h=i;
                for(int d:s[j])h=t[d][h];
                if(h!=u[i])break;
                count[j]++;
            }
        }
        for(auto &r:s)for(int &x:r)if(++x==p)x=0;
    }
    return count;
}
int main(){
    int first,last,start,stop;
    while(cin>>p>>first>>last>>start>>stop){
        Panel s;
        for(auto &r:s){
            int n;cin>>n;
            r.resize(n);
            for(int &x:r)cin>>x;
        }
        for(int e=first;e<last;e++)if(gcd(e,p-1)==1){
            for(int k=start;k<stop;k++)if(gcd(k,p-1)==1){
                for(int c=1;c<p;c++){
                    auto counts=scan(s,e,k,c);
                    for(int n:counts)cout<<n<<' ';
                    cout<<'\n';
                }
            }
        }
        cout.flush();
    }
}
