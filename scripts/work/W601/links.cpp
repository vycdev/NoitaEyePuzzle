#include <iostream>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <cassert>
using namespace std;
struct Evaluator {
    string t;
    int m;
    int rank[83],token[128];
    vector<int> prev[64];
    Evaluator(string s,int cut):t(s),m(cut){
        assert(s.size()<64);
        for(int i=m;i<int(t.size());i++)for(int j=0;j<m;j++)if(s[i]==s[j])prev[i].push_back(j);
    }
    void add(const int *x,int* data){
        int raw=0,eligible=0;
        for(int i=m;i<int(t.size());i++)if(!prev[i].empty()){
            eligible++;
            for(int j:prev[i])if(x[i]==x[j]){raw|=1<<(i-m);break;}
        }
        if(__builtin_popcount(raw)<4)return;
        data[0]++;
        int incompat[10]{};
        bool valid=true;
        for(int j=m;j<int(t.size());j++)if(raw&(1<<(j-m))){
            for(int i=m;i<j;i++)if((raw&(1<<(i-m)))&&((t[i]==t[j])!=(x[i]==x[j]))){
                valid=false;
                incompat[j-m]|=1<<(i-m);
            }
        }
        if(!valid)for(int z=raw;z;z=(z-1)&raw)if(__builtin_popcount(z)==4){
            bool ok=true;
            for(int i=0;i<10;i++)if((z&(1<<i))&&(incompat[i]&z)){ok=false;break;}
            if(ok){valid=true;break;}
        }
        data[1]+=valid;
        fill_n(rank,83,-1);fill_n(token,128,-1);
        bool multi=true,collide=true;
        for(int i=0;i<int(t.size());i++){
            int a=t[i],b=x[i];
            if(rank[b]>=0 && rank[b]!=a)multi=false;
            if(token[a]>=0 && token[a]!=b)collide=false;
            rank[b]=a;token[a]=b;
        }
        data[2]+=multi;
        data[3]+=collide && eligible>=4;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int id,z,n;
    while(cin>>id>>z>>n){
        vector<vector<int>> xs(z);
        for(auto& x:xs){int size;cin>>size;x.resize(size);for(auto& i:x)cin>>i;}
        int counts[4]{};
        for(int j=0;j<n;j++){
            string t;int m;cin>>t>>m;
            Evaluator e(t,m);
            for(auto& x:xs)for(int i=1;i+int(t.size())<=int(x.size());i++)e.add(&x[i],counts);
        }
        cout<<id;
        for(int v:counts)cout<<" "<<v;
        cout<<"\n";
    }
}
