// New chart per complete-word history. Bottom-up prefix equivalence classes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Row=vector<int>;
using Bits=unsigned __int128;
int weight(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Test {
    vector<Row> row;
    int n, longest, capacity, len, ids[9][141]={};
    unsigned steps=0;
    bool solve(int cap, int limit, int horizon) {
        int ok[9][141]={};
        // ids[i][t] includes exactly the live rows sharing the prefix
        // through t-1. Compare the next possible word against each group.
        for(int p=horizon-1;p>=0;p--) for(int i=0;i<int(row.size());i++) {
            int group=ids[i][p];
            if(!group || i!=__builtin_ctz(group)) continue;
            bool works=true;
            Bits available[82]={};
            bool allowed[82];
            fill_n(allowed,n,true);
            for(int live=group;live && works;live&=live-1) {
                int j=__builtin_ctz(live);
                const Row &v=row[j];
                int end=min(horizon,int(v.size()));
                int pos[82];
                fill_n(pos,n,end);
                for(int t=end-1;t>=p;--t) pos[v[t]]=t;
                works=false;
                for(int b=0;b<n;b++) if(allowed[b]){
                    int t=pos[b];
                    if(t==p || t-p>limit || (t+1<end && !ok[j][t+1])) {
                        allowed[b]=false;
                        continue;
                    }
                    for(int k=p;k<t;k++) available[b]|=Bits(1)<<v[k];
                    if(weight(available[b])>cap) {allowed[b]=false;continue;}
                    works=true;
                }
            }
            steps+=n;
            for(int j=0;j<int(row.size());j++) if(group>>j&1) ok[j][p]=works;
        }
        return ok[0][0];
    }
    void run(){
        len=0;
        for(int i=0;i<int(row.size());i++){
            int length=row[i].size();len=max(len,length);
            for(int j=0;j<int(row.size());j++)
                for(int p=0;p<min(length,int(row[j].size()));p++) {
                    ids[i][p]|=1<<j;
                    if(row[i][p]!=row[j][p]) break;
                }
        }
        auto first=[&](int hi,auto yes){
            int lo=0;
            if(!yes(hi))return -1;
            while(hi>lo+1) {
                int m=(lo+hi)/2;
                if(yes(m))hi=m;else lo=m;
            }
            return hi;
        };
        int cost=first(n-1,[&](int c){return solve(c,longest,len);});
        unsigned a=steps;steps=0;
        int word=first(len,[&](int k){return solve(capacity,k,len);});
        unsigned b=steps;steps=0;
        int cut=first(len,[&](int h){return !solve(capacity,longest,h);});
        cout<<cost<<" "<<word<<" "<<cut<<" "<<a<<" "<<b<<" "<<steps<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
        assert(max({a,b,steps})<=2000000);
    }
};
int main(){
    int n,k,c,m;
    while(cin>>n>>k>>c>>m){
        Test t{};
        t.n=n;t.longest=k;t.capacity=c;
        t.row.resize(m);
        for(auto &r:t.row){
            int len;cin>>len;assert(0<len&&len<=140);
            r.resize(len);
            for(auto &x:r){cin>>x;assert(0<=x&&x<n);}
        }
        t.run();
        if(clock()>95.*CLOCKS_PER_SEC) return 1;
    }
}
