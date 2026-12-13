#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Row=array<int,9>;
using V=vector<int>;
using Matrix=vector<Row>;
int sub(int a,int b){return (a+83-b)%83;}
// At each t permit any earlier vector produced in a clean path, earlier
// wire, or common constant. Keep the time buckets separate.
V reach(const Matrix &data,const V &abc){
    bool ok[83]={};for(int c:abc)ok[c]=true;
    vector<Matrix> prev(1);
    for(int s=0;s<83;s++){Row v;v.fill(s);prev[0].push_back(v);}
    V counts;
    for(auto &c:data){
        set<Row> next;
        for(auto &bucket:prev)for(auto &u:bucket){
            Row p;int k=0;
            while(k<9 && ok[p[k]=sub(c[k],u[k])])k++;
            if(k==9)next.insert(p);
        }
        counts.push_back(next.size());
        prev.emplace_back(next.begin(),next.end());
        prev.back().push_back(c);
    }
    return counts;
}
using Byte=unsigned char;
struct Projection {
    const Matrix &data;
    V abc,ids,score;
    int n,pos[83],sz=1;
    vector<vector<pair<int,int>>> pairs;
    vector<Byte> dp;
    int best=0;
    Projection(const Matrix &w,const V &alphabet,const V &group,V weights):
        data(w),abc(alphabet),ids(group),score(weights){
        n=abc.size();fill(pos,pos+83,-1);
        for(int i=0;i<n;i++)pos[abc[i]]=i;
        for(size_t i=0;i<ids.size();i++)sz*=n;
        dp.resize(sz);
        pairs.resize(ids.size());
    }
    // Edge map from predecessor x to current c-x is an involution.
    // Apply each unordered update simultaneously exactly once.
    void visit(int d,int x,int y,int weight){
        if(d==int(ids.size())){
            int a=dp[x],b=dp[y];
            dp[x]=max(a,b+weight);
            dp[y]=max(b,a+weight);
            return;
        }
        for(auto [u,v]:pairs[d]){
            int i=x*n+u,j=y*n+v;
            if(i<=j)visit(d+1,i,j,weight);
        }
    }
    int solve(){
        // Reverse DP. From any current value one can stop or take a
        // later clock and continue from its forced plaintext value.
        for(int t=int(data.size())-1;t>=0;t--){
            for(int j=0;j<int(ids.size());j++){
                pairs[j].clear();
                for(int u=0;u<n;u++){
                    int v=pos[sub(data[t][ids[j]],abc[u])];
                    if(v>=0)pairs[j].push_back({u,v});
                }
            }
            best=max(best,int(*max_element(dp.begin(),dp.end()))+score[t]);
            visit(0,0,0,score[t]);
        }
        return best;
    }
};
int brute(const Matrix& w,const V& abc,const V& ids,V weights){
    int best=0,n=w.size();
    for(int m=1;m<(1<<n);m++){
        int sum=0;
        for(int t=0;t<n;t++)if(m>>t&1)sum+=weights[t];
        bool ok=true;
        for(int j:ids){
            bool valid=false;
            for(int s:abc){
                int y=s;
                bool can=true;
                for(int t=__builtin_ctz(m)+1;t<n;t++)if(m>>t&1){
                    y=sub(w[t][j],y);
                    if(find(abc.begin(),abc.end(),y)==abc.end()){can=false;break;}
                }
                valid|=can;
            }
            ok&=valid;
        }
        if(ok)best=max(best,sum);
    }
    return best;
}
int main(){
    auto start=chrono::steady_clock::now();
    string tag,d,f;
    int r,h;
    while(cin>>tag>>r>>h>>d>>f){
        Matrix data(97);
        for(int j=0;j<r;j++){
            int n;cin>>n;
            for(int t=0,x;t<n;t++){cin>>x;if(t<97)data[t][j]=x;}
        }
        if(tag!="012345678")continue;
        for(int k:{30,41}){
            V abc;
            for(int i=0;i<30;i++)abc.push_back(i);
            if(k==41)for(int c:{30,31,36,37,38,41,42,43,55,56,60})abc.push_back(c);
            auto count=reach(data,abc);
            cout<<k<<" counts";
            for(int x:count)cout<<" "<<x;
            cout<<endl;
            V weights;
            for(int x:count)weights.push_back(x==0);
            for(int dim=1;dim<=4;dim++){
                int low=999,group=0;
                for(int m=1;m<512;m++)if(__builtin_popcount(m)==dim){
                    if(dim==4 && m!=15)continue;
                    V ids;
                    for(int i=0;i<9;i++)if(m>>i&1)ids.push_back(i);
                    int v=Projection(data,abc,ids,weights).solve();
                    if(dim<=2){
                        Matrix small(data.begin(),data.begin()+10);
                        assert(brute(small,abc,ids,weights)==Projection(small,abc,ids,weights).solve());
                    }
                    if(v<low){low=v;group=m;}
                    cout<<k<<" "<<m<<" "<<v<<"\n";
                }
                cerr<<k<<" "<<dim<<" "<<low<<" "<<group<<endl;
            }
        }
        break;
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
