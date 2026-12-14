#include "poly.hpp"
int main(){
    int w,h,kind;
    while(cin>>w>>h>>kind){
        assert(w>=2&&w<=10&&h>0);
        vector<vector<P>> mat(h,vector<P>(w));
        for(auto& row:mat) for(auto& p:row) {
            for(auto& x:p.v) {cin>>x;assert(cin);}
            assert(p.hi()<(N-1)*64);
        }
        vector<int> perm(w);
        iota(perm.begin(),perm.end(),0);
        do{
            P g;
            for(auto& row:mat){
                P a;
                for(int j=0;j<w;j++) a.add(row[perm[j]],j,64*(N-1)-1);
                g=kind?low_gcd(a,g):high_gcd(a,g);
                if(g.hi()==0) break;
            }
            int d=g.hi()+1;
            cout.put(char(d&255));cout.put(char(d>>8));
        }while(next_permutation(perm.begin(),perm.end()));
    }
}
