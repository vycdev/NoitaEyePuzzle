#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Filter{
    int dest[83][32]={},src[83][32]={};
    uint32_t forbidden[136]={};
    int count=0;
};
int main(){
    int n,m,k;
    while(cin>>n>>m>>k){
        vector<int>x(n+1);for(auto&u:x)cin>>u;
        vector<Filter> rules(k);
        for(auto&f:rules){
            int t;cin>>t;
            while(t--){
                int c,u,v;cin>>c>>u>>v;
                assert(!f.dest[u][c]||f.dest[u][c]==v+1);
                assert(!f.src[v][c]||f.src[v][c]==u+1);
                f.dest[u][c]=v+1;f.src[v][c]=u+1;
                for(int i=0;i<n;i++)if((x[i]==u)!=(x[i+1]==v))f.forbidden[i]|=1u<<c;
            }
        }
        while(m--){
            string s;cin>>s;
            assert((int)s.size()==n);
            for(auto&f:rules){
                int i=0;
                for(;i<n;i++)if(f.forbidden[i]&(1u<<(s[i]-63)))break;
                int j=n-1;
                for(;j>=0;j--){
                    int c=s[j]-63;
                    int a=f.dest[x[j]][c],b=f.src[x[j+1]][c];
                    if((a&&a!=x[j+1]+1)||(b&&b!=x[j]+1))break;
                }
                assert((i==n)==(j<0));
                f.count+=i==n;
            }
        }
        for(auto&f:rules)cout<<f.count<<" ";
        cout<<endl;
    }
}
