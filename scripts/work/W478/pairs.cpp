// Universal support bounds. Only aggregate minima, no minimizing rows or translations.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
using Row=array<int,3>;
struct Record {int t; Row v;};
vector<Record> x;
constexpr Bits ONE=1, MASK=(ONE<<83)-1;
int count_bits(Bits a){return __builtin_popcountll(a)+__builtin_popcountll(a>>64);}
int bit_union(Bits s,Bits t){
    int best=83;
    for(int k=0;k<83;k++){
        best=min(best,count_bits(s|t));
        t=((t<<1)&MASK)|(t>>82);
    }
    return best;
}
int hist_union(const vector<int>& a,const vector<int>& b){
    int delta[83]={};
    for(int i:a) for(int j:b) delta[(i+83-j)%83]++;
    return a.size()+b.size()-*max_element(delta,delta+83);
}
Row bound(Row r,int p){
    Bits masks[7]={};
    vector<int> groups[7];
    for(const auto& z:x){
        int i=z.t%p,y=0;
        for(int j=0;j<3;j++) y+=r[j]*z.v[j];
        y%=83;
        masks[i]|=ONE<<y;
        groups[i].push_back(y);
    }
    for(int i=0;i<p;i++){
        auto& g=groups[i];
        sort(g.begin(),g.end());
        g.erase(unique(g.begin(),g.end()),g.end());
        assert(g.size()==count_bits(masks[i]));
    }
    Row ans{};
    int sep[2]={},pairs[2]={};
    for(int i=0;i<p;i++){
        for(int m=0;m<2;m++) sep[m]+=max(0,int(groups[i].size())-30-15*m);
        for(int j=0;j<i;j++){
            int u=bit_union(masks[i],masks[j]);
            assert(u==hist_union(groups[i],groups[j]));
            ans[0]=max(ans[0],u);
            for(int m=0;m<2;m++) pairs[m]+=max(0,u-30-15*m);
        }
    }
    for(int m=0;m<2;m++) ans[m+1]=max(sep[m],(pairs[m]+p-2)/(p-1));
    return ans;
}
void print(Row s){for(int i:s) cout<<i<<" ";cout<<"\n";}
int main(){
    auto start=chrono::steady_clock::now();
    Record t;
    while(cin>>t.t>>t.v[0]>>t.v[1]>>t.v[2]) x.push_back(t);
    assert(!x.empty());
    Row rows[]={{1,0,82},{82,1,1},{0,82,1},{0,1,82},{82,1,0},{1,82,1},
                {1,0,0},{0,1,0},{0,0,1}};
    for(Row r:rows) for(int p=5;p<=7;p++) print(bound(r,p));
    for(int p=5;p<=7;p++){
        Row lo={83,999,999};
        int tested=0;
        for(int a=0;a<=1;a++) for(int b=0;b<(a?83:2);b++)
            for(int c=(a||b?0:1);c<(a||b?83:2);c++){
                auto s=bound({a,b,c},p);
                for(int j=0;j<3;j++) lo[j]=min(lo[j],s[j]);
                tested++;
            }
        assert(tested==6973);
        print(lo);
    }
    cout<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
