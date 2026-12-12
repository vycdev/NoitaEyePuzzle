// Verify W2 cost with pooled mass that cannot supply extra W2 labels.
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;

using Counts = array<int,28>;
struct Segment { int n,d,e,mult; };
// d:e of this window is copied into mult panels, e:n only once.
const Segment segs[] = {{98,2,24,3},{102,24,24,1},{117,24,24,1},
    {136,5,9,4},{123,5,5,1},{118,9,20,3},{119,20,20,1},{113,20,20,1}};
struct Verse {
    vector<int> t;
    map<unsigned,int> cache;
    int lower(unsigned mask) {
        auto it=cache.find(mask);
        if(it!=cache.end()) return it->second;
        vector<int> c(1,0);
        for(int x:t) c.push_back(c.back()+((mask>>x)&1));
        int sum=0;
        for(auto s:segs){
            int best=1028;
            for(int i=0;i+s.n<=(int)t.size();i++){
                int v=c[i+s.n]-c[i+s.e]+s.mult*(c[i+s.e]-c[i+s.d]);
                best=min(best,v);
            }
            sum+=best;
        }
        cache[mask]=sum;
        return sum;
    }
    void run(){
        set<pair<int,int>> starts;
        for(int i=0;i+98<=(int)t.size();i++) starts.emplace(t[i],t[i+1]);
        int eligible=0,raw=0,extra=0,open=0;
        int worst=1000000,near=-1;
        for(int i=0;i+101<=(int)t.size();i++){
            Counts g{},h{};
            for(int j=2;j<101;j++){
                int x=t[i+j]; ++g[x];
                if(j>2 && x==t[i+j-1]) h[x]=1;
            }
            int base=0;
            for(int x=0;x<28;x++) base+=(g[x]>0)+h[x];
            if(base<26) continue;
            for(auto pair:starts){
                int a=pair.first,b=pair.second;
                Counts f=g,d=h;
                f[a]++; f[b]++;
                if(a==b) d[a]=1;
                if(b==t[i+2]) d[b]=1;
                int need=61;
                for(int x=0;x<28;x++) need-=(f[x]>0)+d[x];
                if(need>33) continue;
                eligible++;
                Counts fixed=f; fixed[a]+=8; fixed[b]+=8;
                // Minimum cost to buy each count of signs over the baseline.
                int dp[34]={};
                for(int j=1;j<=need;j++)dp[j]=1028;
                for(int x=0;x<28;x++){
                    for(int j=need;j>0;j--){
                        for(int k=1;k<=j && k+1+d[x]<=min(f[x],5);k++){
                            int cost=max(0,(k+d[x])*3081/101+1-fixed[x]);
                            dp[j]=min(dp[j],dp[j-k]+cost);
                        }
                    }
                }
                if(dp[need]>910) continue;
                raw++;
                for(int j=2;j<5;j++) fixed[t[i+j]]+=5;
                unsigned always=0,clip=0;
                for(int x=0;x<28;x++){
                    if(f[x]<2 || (d[x] && f[x]==2)) always|=1u<<x;
                    else if(d[x]) clip|=1u<<x;
                }
                // min(P,H) = min over paying P or paying H independently.
                const int slack=1027*101-3081*need;
                bool pass=false;
                int margin=1000000;
                for(unsigned sub=clip;;sub=(sub-1)&clip){
                    int w=__builtin_popcount(clip^sub)*3081;
                    unsigned mask=always|sub;
                    for(int x=0;x<28;x++) if(mask>>x&1) w+=101*fixed[x];
                    if(w<slack){
                        extra++;
                        w+=101*lower(mask);
                    }
                    margin=min(margin,w-slack);
                    if(w<slack) pass=true;
                    if(!sub) break;
                }
                if(margin<worst){worst=margin;near=i;}
                if(pass){
                    open++;
                    cout<<"P "<<i<<" "<<a<<" "<<b<<" "<<need<<" "<<margin<<"\n";
                }
            }
        }
        cout<<"R "<<eligible<<" "<<raw<<" "<<extra<<" "<<cache.size()<<" "<<open<<" "<<worst<<" "<<near<<endl;
    }
};
int main(){
    string s;
    while(cin>>s){
        Verse v;
        for(char c:s) v.t.push_back(c-'A');
        v.run();
    }
}
