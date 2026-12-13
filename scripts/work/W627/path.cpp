// Anonymous dual bounds only. No queue assignment is reconstructed.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
using namespace std;
using V=vector<int>;
using Matrix=vector<V>;
constexpr int U=10000, INF=100000000;
int bad(int x){return x<30?0:U;}
int sub(int x,int y){return x-y+(x<y?83:0);}
struct Dual {
    V a,b;
    int val;
};
// Rectangular Hungarian, all real target clocks required. Each source row
// is used at most once. Terminal charges are extracted as row constants.
Dual assignment(const Matrix& w,V& mate){
    int n=w.size(),m=w[0].size();
    V a(n+1),b(m+1),p(m+1),pred(m+1);
    for(int t=1;t<=n;t++){
        int col=0;
        p[0]=t;
        V low(m+1,INF*2),seen(m+1);
        do{
            seen[col]=1;
            int row=p[col],step=INF,j=0;
            for(int y=1;y<=m;y++)if(!seen[y]){
                int slack=w[row-1][y-1]-a[row]-b[y];
                if(slack<low[y]){low[y]=slack;pred[y]=col;}
                if(low[y]<step){step=low[y];j=y;}
            }
            assert(j);
            for(int y=0;y<=m;y++)if(seen[y]){a[p[y]]+=step;b[y]-=step;}else low[y]-=step;
            col=j;
        }while(p[col]);
        do{p[col]=p[pred[col]];col=pred[col];}while(col);
    }
    mate.assign(n,-1);
    int val=0;
    for(int y=1;y<=m;y++){
        assert(b[y]<=0);
        if(p[y]){mate[p[y]-1]=y-1;val+=w[p[y]-1][y-1];}
    }
    assert(val==-b[0]);
    return {V(a.begin()+1,a.end()),V(b.begin()+1,b.end()),val};
}
using Prices=vector<vector<array<int,83>>>;
struct Panel {
    int n,r;
    Matrix wire;
    Prices q,velocity;
    V literal;
    void restrict_seeds(){
        for(int j=0;j<5;j++)
            for(char ch:string("eyespot_")+char('a'+j))literal.push_back(ch%83);
    }
    Panel(Matrix rows):wire(rows){
        n=0;r=rows.size();
        for(auto &v:wire)n=max(n,int(v.size()));
        q.resize(r);
        for(int i=0;i<r;i++)q[i].resize(wire[i].size());
        velocity=q;
        for(auto &row:q)for(auto &cell:row)for(int x=0;x<83;x++)cell[x]=bad(x)/2;
    }
    Dual evaluate(bool plain,int step){
        Matrix cost(n,V(n+45,INF));
        // Outgoing charge can be normalized to minimum zero at every cell.
        if(plain)for(auto &row:q)for(auto &cell:row){
            int z=*min_element(cell.begin(),cell.end());
            for(int &x:cell)x-=z;
        }
        V seed(n);
        for(int t=0;t<n;t++){
            int best=INF;
            for(int z=0;z<(literal.empty()?83:45);z++){
                int s=literal.empty()?z:literal[z];
                int sum=0;
                for(int i=0;i<r;i++)if(t<int(wire[i].size())){
                    int x=sub(wire[i][t],s);
                    sum+=bad(x)-(plain?q[i][t][x]:0);
                }
                if(!literal.empty())cost[t][n+z]=sum;
                if(sum<best){best=sum;seed[t]=s;}
            }
            if(literal.empty())fill(cost[t].begin()+n,cost[t].end(),best);
            for(int u=0;u<=t-9;u++)cost[t][u]=0;
            for(int i=0;i<r;i++)if(t<int(wire[i].size())){
                int c=wire[i][t];
                int inner[83];
                if(plain)for(int x=0;x<83;x++)inner[x]=bad(sub(c,x))-q[i][t][sub(c,x)];
                for(int u=0;u<=t-9;u++){
                    if(!plain){cost[t][u]+=bad(sub(c,wire[i][u]));continue;}
                    int v=INF;
                    for(int x=0;x<83;x++)v=min(v,inner[x]+q[i][u][x]);
                    cost[t][u]+=v;
                }
            }
        }
        V mate;
        auto dual=assignment(cost,mate);
        if(!step)return dual;
        for(int i=0;i<r;i++){
            int len=wire[i].size();
            V incoming(len),outgoing(len,-1);
            for(int t=0;t<len;t++){
                int u=mate[t],c=wire[i][t];
                if(u>=n)incoming[t]=sub(c,literal.empty()?seed[t]:literal[u-n]);
                else{
                    int v=INF;
                    for(int x=0;x<83;x++){
                        int y=sub(c,x);
                        int z=q[i][u][x]+bad(y)-q[i][t][y];
                        if(z<v || (z==v && x==incoming[u])){
                            v=z;incoming[t]=y;outgoing[u]=x;
                        }
                    }
                }
            }
            for(int t=0;t<len;t++){
                auto &cell=q[i][t];
                auto &v=velocity[i][t];
                if(outgoing[t]<0)outgoing[t]=cell[incoming[t]]==0 ? incoming[t] :
                    int(min_element(cell.begin(),cell.end())-cell.begin());
                for(int x=0;x<83;x++){
                    v[x]=v[x]*8/10+step*((x==outgoing[t])-(x==incoming[t]));
                    cell[x]+=v[x];
                }
            }
        }
        return dual;
    }
};
void save(ostream& os,string tag,char f,const Dual &d){
    os<<tag<<" "<<f<<" "<<d.val;
    for(auto x:d.a)os<<" "<<x;
    for(auto x:d.b)os<<" "<<x;
    os<<"\n";
}
#ifndef FIXED
int main(){
    auto start=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    string tag,d,f;
    int r,h;
    ofstream traces("results/work/W627/duals.txt");
    ofstream prices("results/work/W627/prices.txt");
    while(cin>>tag>>r>>h>>d>>f){
        Matrix wire(r);
        for(auto &v:wire){int n;cin>>n;v.resize(n);for(int &x:v)cin>>x;}
        if(r==1)continue;
        Panel model(wire);
        auto c=model.evaluate(false,0),p=model.evaluate(true,0);
        save(traces,tag,'C',c);save(traces,tag,'P',p);
        if(!h)assert((f=="C"?c:p).val<=0);
        if(tag!="012345678")continue;
        cerr<<"base "<<c.val<<" "<<p.val<<endl;
        int best=p.val,updates=0;
        Prices optimal=model.q;
        Dual certificate=p;
        for(int j=0;j<8000 && elapsed()<600;j++){
            Prices before=model.q;
            int step=max(1,int(450*exp(-j/1300.0)));
            auto dual=model.evaluate(true,step);
            if(dual.val>best){
                best=dual.val;optimal=before;certificate=dual;
            }
            updates++;
            if(updates%1000==0)cerr<<updates<<" "<<best<<" "<<elapsed()<<endl;
        }
        model.q=optimal;
        assert(model.evaluate(true,0).val==best);
        save(traces,tag,'Q',certificate);
        for(auto &row:model.q)for(auto &cell:row){
            for(int x:cell)prices<<x<<" ";
            prices<<"\n";
        }
        cerr<<"updates "<<updates<<" best "<<best<<endl;
    }
    cerr<<"seconds "<<elapsed()<<endl;
}
#endif
