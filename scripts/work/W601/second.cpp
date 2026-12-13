// Independent decision at fixed thresholds. No precomputed domains of tuples.
#include <iostream>
#include <vector>
#include <string>
#include <set>
#include <cassert>
#include <chrono>
#include <algorithm>
using namespace std;
using V=vector<int>;
using Clock=chrono::steady_clock;
int n,m,limit,span,step;
V x,slots,path,byrank[83],order,counts,at[128];
bool used[83]{};
string t;
auto start=Clock::now();
long long visits=0;
bool assign_next(int h){
    if(h==int(order.size()))return true;
    if((++visits&1048575)==0&&Clock::now()-start>chrono::seconds(1200))exit(2);
    int i=order[h],lo=slots[i]+1,hi=limit-(slots.back()-slots[i]);
    for(int k=0;k<h;k++){
        int j=order[k],v=path[j];
        if(j<i){
            lo=max(lo,v+slots[i]-slots[j]);
            hi=min(hi,v+min(span-1,(i-j)*step));
        }else{
            hi=min(hi,v-slots[j]+slots[i]);
            lo=max(lo,v-min(span-1,(j-i)*step));
        }
    }
    if(lo>hi)return false;
    auto& a=at[int(t[i])];
    if(a.front()!=i){
        for(int p:byrank[x[path[a.front()]]])if(lo<=p && p<=hi){
            path[i]=p;
            if(assign_next(h+1))return true;
        }
    }else{
        for(int p=lo;p<=hi;p++)if(!used[x[p]] && byrank[x[p]].size()>=a.size()){
            used[x[p]]=true;
            path[i]=p;
            bool ok=assign_next(h+1);
            used[x[p]]=false;
            if(ok)return true;
        }
    }
    return false;
}
bool decide(int s,int d){
    if(s<=slots.back()||limit<=slots.back())return false;
    span=s;step=d;
    return assign_next(0);
}
bool prepare(){
    order.clear();path.resize(n);
    for(auto& a:at)a.clear();
    for(int i=0;i<n;i++)at[int(t[i])].push_back(i);
    V letters;
    for(int c=0;c<128;c++)if(!at[c].empty())letters.push_back(c);
    if(letters.size()>counts.size())return false;
    stable_sort(letters.begin(),letters.end(),[](int a,int b){return at[a].size()>at[b].size();});
    int j=0;
    for(int c:letters){
        if(int(at[c].size())>counts[j++])return false;
        order.insert(order.end(),at[c].begin(),at[c].end());
    }
    return true;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int id,templates;
    while(cin>>id>>templates){
        vector<V> xs(9);
        for(auto& y:xs){
            int z;cin>>z;y.resize(z);for(int& v:y)cin>>v;
        }
        vector<string> texts(templates);
        vector<V> coordinates(templates);
        V cut(templates);
        for(int i=0;i<templates;i++){
            cin>>texts[i]>>cut[i];
            coordinates[i].resize(texts[i].size());
            for(int& v:coordinates[i])cin>>v;
        }
        int total=0,shortest=0,tight=0;
        for(int p=0;p<9;p++){
            x=xs[p];m=int(x.size())-1;
            for(auto& v:byrank)v.clear();
            for(int i=1;i<=m;i++)byrank[x[i]].push_back(i);
            counts.clear();
            for(auto& v:byrank)if(!v.empty())counts.push_back(v.size());
            sort(counts.rbegin(),counts.rend());
            for(int i=0;i<templates;i++){
                t=texts[i];slots=coordinates[i];n=t.size();limit=m;
                bool ok=prepare()&&decide(999,999);
                if(ok){
                    total++;
                    shortest|=decide(130,999);
                    tight|=decide(999,16);
                }
                if(id<0){
                    n=cut[i];
                    limit=m-slots.back()+slots[n-1];
                    t.resize(n);slots.resize(n);
                    bool pre=prepare()&&decide(999,999);
                    assert(!ok||pre);
                    if(pre)cout<<"p "<<i<<" "<<p<<" "<<ok<<"\n";
                }
            }
        }
        cout<<id<<" "<<total<<" "<<shortest<<" "<<tight<<"\n";
    }
    cerr<<visits<<" visits in "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
}
