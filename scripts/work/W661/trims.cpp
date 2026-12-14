#include "poly.hpp"
#include <string>

P cut(const P& raw,int n,int right){
    P a;
    int m=right/64, s=right%64;
    for(int i=0;i<=(n-1)/64;i++){
        a.v[i]=raw.v[i+m]>>s;
        if(s) a.v[i]|=raw.v[i+m+1]<<(64-s);
    }
    if(n%64) a.v[n/64]&=(U(1)<<(n%64))-1;
    return a;
}
int main(){
    int w,kind;
    while(cin>>w>>kind){
        array<int,9> n;
        array<P,9> x;
        for(int i=0;i<9;i++){
            string z;cin>>z;
            n[i]=z.size();
            assert(n[i]>0&&n[i]<1400);
            for(int j=0;j<n[i];j++) if(z[n[i]-1-j]=='1')
                x[i].v[j/64]|=U(1)<<(j%64);
        }
        int a=kind?7:1,b=kind?6:3;
        assert(n[a]-n[b]==w);
        int m=*min_element(n.begin(),n.end());
        for(int k:n) assert((k-m)%w==0&&k+*max_element(n.begin(),n.end())-m<64*(N-1));
        for(int l=0;l<m;l++) for(int r=0;r<m-l;r++){
            int t=l+r;
            P base=cut(x[b],n[b]-t,r);
            P gap=cut(x[a],n[a]-t,r);
            gap.add(base,0,n[b]-t-1);
            P g;
            for(int j=0;j<9;j++){
                int i=kind?8-j:j;
                if(i==a||i==b) continue;
                P diff=cut(x[i],n[i]-t,r);
                diff.add(base,0,n[b]-t-1);
                P v;
                v.add(diff,n[b]-m,max(n[i],n[b])-t-1);
                // (X^ni + X^nb) / (X^w + 1), cancelling common X^min.
                for(int h=min(n[i],n[b]);h<max(n[i],n[b]);h+=w)
                    v.add(gap,h-m,n[a]-t-1);
                g=kind?low_gcd(v,g):high_gcd(v,g);
                if(g.hi()==0) break;
            }
            int q=g.hi()+1;
            cout.put(char(q&255));cout.put(char(q>>8));
        }
    }
}
