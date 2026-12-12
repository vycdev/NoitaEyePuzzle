// Longest shared routed opening, by exact prefix sorting and interval scheduling.
#include <algorithm>
#include <array>
#include <iostream>
#include <cassert>
#include <vector>
using namespace std;
constexpr int L[9]={98,102,117,101,136,123,118,119,113};
struct Item{
    array<unsigned char,24> code;
    int j,pos;
    bool operator<(const Item& o)const{
        if(code!=o.code) return code<o.code;
        return pos==o.pos?j<o.j:pos<o.pos;
    }
};
using Plan=array<int,9>;
struct Result{int n=0,s=0;Plan p{};};
bool schedule(vector<Item>::iterator begin,vector<Item>::iterator end,int k,Plan& plan){
    int seen=0;
    for(auto it=begin;it!=end;it++) seen|=1<<it->j;
    if(__builtin_popcount(seen)<k) return false;
    array<vector<int>,9> starts;
    for(auto it=begin;it!=end;it++) starts[it->j].push_back(it->pos);
    for(auto& a:starts) sort(a.begin(),a.end());
    int when[512],last[512];
    fill(when,when+512,1000000000);when[0]=0;
    for(int mask=0;mask<512;mask++) if(when[mask]<1000000000){
        for(int j=0;j<9;j++) if(!(mask>>j&1)){
            auto& v=starts[j];
            auto p=lower_bound(v.begin(),v.end(),when[mask]);
            if(p==v.end()) continue;
            int m=mask|(1<<j);
            if(*p+L[j]>=when[m]) continue;
            when[m]=*p+L[j];last[m]=j;
            if(__builtin_popcount(m)==k){
                plan.fill(-1);
                while(m){
                    int i=last[m];
                    plan[i]=when[m]-L[i];
                    m^=1<<i;
                }
                return true;
            }
        }
    }
    return false;
}
int main(){
    int count;
    while(cin>>count){
        vector<vector<int>> source(count);
        bool head[29]={};
        for(auto& r:source){
            int n;cin>>n;
            r.resize(n);
            for(int& x:r) cin>>x;
            for(int p=0;p+136<=n;p++) head[r[p]]=true;
        }
        Result best[10];
        for(int s=1;s<=32;s++){
            vector<Item> rows;
            int offset=0;
            for(auto& r:source){
                for(int j=0;j<9;j++) for(int p=0;p+L[j]<=int(r.size());p++){
                    if(!head[r[p]]) continue;
                    Item e;
                    e.j=j;e.pos=offset+p;e.code[0]=r[p];
                    int tags[136],cursor=0,z=66;
                    for(int i=1;i<L[j];i++) tags[i-1]=i;
                    for(int t=1;t<24;t++){
                        int n=L[j]-t;
                        cursor=(cursor+s-1+z)%n;
                        int y=(r[p+tags[cursor]]+17*t)%82;
                        z=y+(y>=z);
                        e.code[t]=z;
                        for(int i=cursor;i<n-1;i++) tags[i]=tags[i+1];
                    }
                    rows.push_back(e);
                }
                offset+=r.size();
            }
            sort(rows.begin(),rows.end());
            cout<<rows.size();
            for(int k:{2,3,9}){
                auto& b=best[k];
                for(int n=b.n+1;n<=24;n++){
                    bool success=false;
                    auto u=rows.begin();
                    while(u!=rows.end()){
                        auto v=u+1;
                        while(v!=rows.end()&&equal(u->code.begin(),u->code.begin()+n,v->code.begin())) ++v;
                        if(v-u>=k && schedule(u,v,k,b.p)){
                            success=true;b.n=n;b.s=s;break;
                        }
                        u=v;
                    }
                    if(!success) break;
                }
                cout<<" "<<b.n;
            }
            cout<<"\n";
        }
        for(int k:{2,3,9}){
            cout<<best[k].s;
            for(int x:best[k].p) cout<<" "<<x;
            cout<<"\n";
        }
        cout<<flush;
    }
}
