// Independent omission check: fix equal positions between the nearest anchors.
#include <algorithm>
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Scan {
    vector<int> y;
    vector<vector<int>> next, remaining;
    array<int,45> fixed{};
    vector<vector<int>> groups;
    int m;
    long long trials=0;
    Scan(vector<int> r):y(r) {
        next.assign(y.size()+1,vector<int>(83,y.size()));
        remaining.assign(y.size()+1,vector<int>(83,0));
        for(int i=int(y.size())-1;i>=0;--i){
            next[i]=next[i+1]; next[i][y[i]]=i;
            remaining[i]=remaining[i+1]; ++remaining[i][y[i]];
        }
    }
    bool place(int g,int k,int label){
        if(g==int(groups.size()))return true;
        auto& v=groups[g];
        if(k==int(v.size()))return place(g+1,0,-1);
        int i=v[k],left=i-1,right=i+1;
        while(fixed[left]<0)--left;
        while(fixed[right]<0)++right;
        int a=fixed[left]+i-left-1,b=fixed[right]+i-right-1;
        if(a>b)return false;
        for(int j=k?next[a][label]:a;j<=b;j=k?next[j+1][label]:j+1){
            if(!k && remaining[j][y[j]]<int(v.size()))continue;
            fixed[i]=j+1;
            if(place(g,k+1,y[j]))return true;
            fixed[i]=-1;
        }
        return false;
    }
    bool test(const string& s){
        ++trials;
        groups.clear(); m=s.size();
        vector<vector<int>> loc(128);
        for(int i=1;i<=m;++i)loc[s[i-1]].push_back(i);
        for(auto& v:loc)if(v.size()>1)groups.push_back(v);
        sort(groups.begin(),groups.end(),[](auto& a,auto& b){
            if(a.size()!=b.size())return a.size()>b.size();
            return a.back()-a.front()>b.back()-b.front();
        });
        fixed.fill(-1);fixed[0]=0;fixed[m+1]=y.size()+1;

        return place(0,0,-1);
    }
    bool remove(const string& s,int d,int j){
        if(!d)return test(s);
        for(int i=j;i<=int(s.size())-d;++i)
            if(remove(s.substr(0,i)+s.substr(i+1),d-1,i))return true;
        return false;
    }
};
#ifndef PROJECTION
int main(){
    int n;
    while(cin>>n){
        vector<int> y(n);
        for(auto& v:y)cin>>v;
        Scan scan(y);
        for(int h=0;h<3;++h){
            string s;
            cin>>s;
            int k=0;
            scan.trials=0;
            for(;k<=5;++k)if(scan.remove(s,k,0))break;
            cout<<k<<" "<<scan.trials;
            for(int j=0;j<8;++j){cin>>s;cout<<" "<<int(scan.test(s));}
            cout<<endl;
        }
    }
}
#endif
