// Anonymous erasure distances. Keep a mask of sites, never an inferred chart.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <map>
#include <set>
#include <numeric>
using namespace std;
struct Cell{
    int w=0, b=0;
    bool a=false, left=false,right=false;
    int outside()const{return a?b:0;}
    bool lock()const{return left&&right;}
};
using Edge=pair<int,int>;
struct Instance{
    int cut,n,k;
    vector<int> t,f;
    vector<vector<int>> rows;
    void read(){
        cin>>cut>>n>>k;
        t.resize(n);f.resize(n);
        for(auto& x:t)cin>>x;
        for(auto& x:f)cin>>x;
        int m;cin>>m;
        rows.resize(m);
        for(auto& r:rows){
            int z;cin>>z;r.resize(z);
            for(auto& x:r)cin>>x;
        }
    }
};
struct Scan{
    const Instance& data;
    int y[100],k,n;
    Cell cells[84][84]{};
    bool blocked[84]{},taken[84]{};
    vector<Edge> shared;
    vector<int> labels;
    int score[3];
    string keep[3];
    long long checked=0;
    Scan(const Instance& d):data(d),k(d.k),n(d.n){}
    void placement(int p,int j,int q,int l){
        fill(score,score+3,-1);
        shared.clear();labels.clear();
        bool seen[84]={};
        for(int i=0;i<n;++i){
            int x=y[i]=1+(i<data.cut?data.rows[p][j+i]:data.rows[q][l+i-data.cut]);
            if(!seen[x]){seen[x]=true;labels.push_back(x);}
            auto& e=cells[data.t[i]][x];++e.w;
            if(i<data.cut){
                if(data.f[i]) e.a=true;else e.left=true;
            }else{
                if(data.f[i]) ++e.b;else e.right=true;
            }
        }
        // Each token class needs a distinct column. Zero weights allow erasure.
        for(int x=1;labels.size()<k;x++)if(!seen[x])labels.push_back(x);
        for(int v=1;v<=k;v++)for(int x:labels){
            auto e=cells[v][x];
            if(e.outside()||e.lock())shared.emplace_back(v,x);
        }
        fill(bindings,bindings+k+1,0);
        evaluate(0);
        branch(0,0,false);
        for(int i=0;i<n;++i)cells[data.t[i]][y[i]]=Cell{};
    }
    int bindings[84];
    void branch(int start,int count,bool lock){
        if(count>=4){
            evaluate(1);
            if(lock){evaluate(2);return;}
        }
        for(int i=start;i<shared.size();++i){
            auto [v,x]=shared[i];
            if(blocked[v]||taken[x])continue;
            auto e=cells[v][x];
            if((count>=4||!e.outside())&&(lock||!e.lock()))continue;
            bindings[v]=x;
            blocked[v]=taken[x]=true;
            branch(i+1,count+e.outside(),lock||e.lock());
            blocked[v]=taken[x]=false;
            bindings[v]=0;
        }
    }
    void evaluate(int arm){
        ++checked;
        int m=labels.size(),owner[84]={},u[84]={},v[84]={},way[84],slack[84];
        // Shortest augmenting paths for cost -multiplicity on residual classes.
        for(int a=1;a<=k;++a)if(!blocked[a]){
            owner[0]=a;
            int j=0;
            bool used[84]={};
            fill(slack,slack+m+1,10000);
            do{
                used[j]=true;
                int b=owner[j],d=10000,next=0;
                for(int h=1;h<=m;h++)if(!used[h]&&!taken[labels[h-1]]){
                    int z=-cells[b][labels[h-1]].w-u[b]-v[h];
                    if(z<slack[h]){slack[h]=z;way[h]=j;}
                    if(slack[h]<d){d=slack[h];next=h;}
                }
                assert(next);
                for(int h=0;h<=m;h++){
                    if(used[h]){u[owner[h]]+=d;v[h]-=d;}
                    else slack[h]-=d;
                }
                j=next;
            }while(owner[j]);
            do{
                int prev=way[j];
                owner[j]=owner[prev];j=prev;
            }while(j);
        }
        int chosen[84]={};
        int dual=0,primal=0;
        for(int i=1;i<=k;i++)if(!blocked[i])dual-=u[i];
        for(int j=1;j<=m;j++)if(!taken[labels[j-1]]){
            assert(v[j]<=0);
            dual-=v[j];
            if(owner[j]){
                chosen[owner[j]]=labels[j-1];
                primal+=cells[owner[j]][labels[j-1]].w;
            }
            for(int i=1;i<=k;i++)if(!blocked[i])assert(-u[i]-v[j]>=cells[i][labels[j-1]].w);
        }
        assert(dual==primal);
        for(int i=1;i<=k;++i)if(blocked[i]){
            chosen[i]=bindings[i];primal+=cells[i][bindings[i]].w;
        }
        if(primal>score[arm]){
            score[arm]=primal;
            keep[arm].clear();
            for(int i=0;i<n;i++)keep[arm]+=chosen[data.t[i]]==y[i]?'1':'0';
        }
    }
};
int main(){
    int tests;cin>>tests;
    while(tests--){
        Instance d;d.read();Scan s(d);
        map<int,int> hist[3];
        int best[3]={-1,-1,-1};
        string witness[3];
        for(int p=0;p<d.rows.size();p++)for(int q=0;q<d.rows.size();q++)if(p!=q)
        for(int j=0;j+d.cut<=d.rows[p].size();j++)for(int l=0;l+d.n-d.cut<=d.rows[q].size();l++){
            s.placement(p,j,q,l);
            for(int a=0;a<3;a++){
                hist[a][s.score[a]]++;
                if(s.score[a]>best[a]){
                    best[a]=s.score[a];
                    witness[a]=to_string(p)+" "+to_string(j)+" "+to_string(q)+" "+to_string(l)+" "+s.keep[a];
                }
            }
        }
        cout<<s.checked<<'\n';
        for(int a=0;a<3;a++){
            cout<<best[a]<<' '<<witness[a]<<'\n';
            for(auto [k,v]:hist[a])cout<<k<<' '<<v<<' ';
            cout<<'\n';
        }
    }
}
