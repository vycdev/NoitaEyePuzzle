// Scalar independent recount by propagating the inverse permutation
// from each possible end, then reindexing per common initial state.
#include <iostream>
#include <cassert>
#include <vector>
#include <algorithm>
using namespace std;

int main(){
    int q,d,model,lo,hi,first,last;
    while(cin>>q>>d>>model>>lo>>hi>>first>>last){
        vector<vector<int>> p(9);
        for(auto &s:p){
            int n;cin>>n;
            while(n--){int x;cin>>x;s.push_back(x);}
            reverse(s.begin(),s.end());
        }
        long long cnt[27]={};
        auto norm=[q](int x){return (x%q+q)%q;};
        int root[83]={},recip[83]={};
        for(int i=1;i<q;i++){
            int t=i;
            for(int j=1;j<d;j++)t=t*i%q;
            root[t]=i;
            for(int j=1;j<q;j++)if(i*j%q==1)recip[i]=j;
        }
        for(int j=1;j<q;j++)assert(root[j] && recip[j]);
        for(int m=lo;m<hi;m++)for(int k=first;k<last;k++)for(int offset=0;offset<q;offset++){
            unsigned char dict[83][83],end[83][9];
            for(int i=0;i<q;i++){
                int v=i+k;
                int t=offset+(model==2?v*v*v:model==1?k*i:i);
                int shift=model==1?i:0;
                for(int y=0;y<q;y++)dict[i][y]=norm(root[norm((y-norm(t))*recip[m])]-shift);
            }
            for(int j=0;j<9;j++){
                unsigned char start[83];
                for(int y=0;y<q;y++)start[y]=y;
                for(int x:p[j]){
                    auto f=dict[x];
                    for(int y=0;y<q;y++)start[y]=f[start[y]];
                }
                for(int y=0;y<q;y++)end[start[y]][j]=y;
            }
            for(int h=0;h<q;h++){
                int freq[83]={},high=0;
                for(auto y:end[h])high=max(high,++freq[y]);
                int n=freq[end[h][0]];
                cnt[8+n]++;
                cnt[17+high]++;
                for(int i=0;i<9 && end[h][i]==end[h][0];i++)cnt[i]++;
            }
        }
        for(auto x:cnt)cout<<x<<' ';
        cout<<endl;
    }
}
