// Build the forward table for each scalar once. The sign polynomial
// and bias enter only through the index into those 83 transition rows.
#include "walk.hpp"
using Counts=array<int,9>;
int main(){
    int A;
    while(cin>>p>>A){
        Panel raw;
        for(auto &r:raw){
            int n;cin>>n;
            r.resize(n);
            for(int &x:r)cin>>x;
        }
        vector<Table> table(p);
        for(int c=1;c<p;c++)for(int x=0;x<p;x++)
            for(int h=0;h<p;h++)table[c][x][h]=(c*h*h*h+x)%p;
        for(int B=0;B<(A==-2?1:p);B++){
            auto s=raw;
            for(auto &r:s)for(int &x:r)x=A==-2?x:(x*(B+x*(A==-1?1:A+x)))%p;
            for(int c=1;c<p;c++){
                auto &t=table[c];
                Counts n={};
                for(int b=0;b<p;b++){
                    State first={},second={};
                    walk(first,s[0],t);walk(second,s[1],t);
                    n[0]+=p;
                    for(int i=0;i<p;i++)if(first[i]==second[i]){
                        n[1]++;
                        for(int j=2;j<9;j++){
                            int h=i;
                            for(int x:s[j])h=t[x][h];
                            if(h!=first[i])break;
                            n[j]++;
                        }
                    }
                    for(auto &r:s)for(int &x:r)if(++x==p)x=0;
                }
                for(int x:n)cout<<x<<' ';
                cout<<'\n';
            }
        }
        cout.flush();
    }
}
