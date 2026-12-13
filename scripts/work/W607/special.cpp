#include <array>
#include <vector>
#include <algorithm>
#include <numeric>
#include <iostream>
#include <cassert>
using namespace std;
using Mask=unsigned __int128;
using Row=array<int,83>;
Mask bit(int i){return Mask(1)<<i;}
int main(){
    vector<vector<int>> Y(9);
    for(auto &t:Y){int n;cin>>n;t.resize(n);for(int &x:t)cin>>x;}
    for(int a=0;a<81;a++)for(int b=a+1;b<82;b++)for(int c=b+1;c<83;c++){
        Mask skip=bit(a)|bit(b)|bit(c);
        Row parent,size; iota(parent.begin(),parent.end(),0);size.fill(1);
        auto root=[&](int i){while(i!=parent[i])i=parent[i];return i;};
        int prev[83*83];fill_n(prev,83*83,-1);
        for(auto &y:Y){
            for(int i=0;i+1<int(y.size());i++) if(!((bit(y[i])|bit(y[i+1]))&skip)){
                int k=(i?y[i-1]:66)*83+y[i];
                if(prev[k]<0)prev[k]=y[i+1];
                else{
                    int r=root(prev[k]),s=root(y[i+1]);
                    if(r!=s){parent[r]=s;size[s]+=size[r];size[r]=0;}
                }
            }
        }
        if(*max_element(size.begin(),size.end())<=20)cout<<a<<" "<<b<<" "<<c<<"\n";
    }
    int first[83][9];
    for(int r=0;r<83;r++)for(int j=0;j<9;j++)
        first[r][j]=find(Y[j].begin(),Y[j].end(),r)-Y[j].begin();
    int total=0;Mask covered=0;
    for(int a=0;a<80;a++)for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        Mask group=bit(a)|bit(b)|bit(c)|bit(d);
        Mask heads=0,alt=0;
        for(int j=0;j<9;j++){
            int t=min({first[a][j],first[b][j],first[c][j],first[d][j]});
            if(t<int(Y[j].size()))heads|=bit(Y[j][t]);
            for(int r:Y[j]) if(group&bit(r)){alt|=bit(r);break;}
        }
        assert(heads==alt);
        if(!(heads&(heads-1))){total++;covered|=group;}
    }
    cout<<total<<" "<<83-__builtin_popcountll(covered)-__builtin_popcountll(covered>>64)<<endl;
}
