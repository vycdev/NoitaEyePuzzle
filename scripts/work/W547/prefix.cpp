#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using V=vector<int>;
using Rows=vector<V>;
struct Drop{int a,b;};
vector<Drop> choices[29][3];
void init(){
    for(int n=3;n<=28;n++){
        choices[n][0].push_back({-1,-1});
        for(int i=n-1;i>=0;i--){
            choices[n][1].push_back({i,-1});
            for(int j=i-1;j>=0;j--)choices[n][2].push_back({i,j});
        }
    }
}
string signature(const int *x,int n,Drop d){
    // Full indices of first occurrences, one byte each. No lossy encoding.
    static int ticket[10000],pos[10000],id;
    id++;
    string result(n-(d.a>=0)-(d.b>=0),' ');
    int j=0;
    for(int i=0;i<n;i++)if(i!=d.a&&i!=d.b){
        int v=x[i];
        if(ticket[v]!=id)pos[v]=j;
        result[j++]=pos[v];ticket[v]=id;
    }
    return result;
}
struct Record{int window;Drop sign;};
struct Item{Drop word,sign;};
using Index=unordered_map<string,vector<Record>>;
using List=vector<Item>;
struct Layer{
    Index index[29];
    void add(const V& signs,int w){
        int n=signs.size();
        for(int m=n-2;m<=n+2;m++){
            int lost=min(2,2+n-m);
            for(Drop d:choices[n][lost])index[m][signature(signs.data(),n,d)].push_back({w,d});
        }
    }
    template<class Emit>void scan(const int* x,int m,int n,Emit emit)const{
        int lost=min(2,2+m-n);
        for(Drop a:choices[m][lost]){
            auto it=index[m].find(signature(x,m,a));
            if(it!=index[m].end())for(auto b:it->second)emit(b.window,Item{a,b.sign});
        }
    }
};
struct Query{
    int n,m;
    const int *x,*y;
    const List* items;
};
bool compatible(const Query *q,int total){
    int u[78],v[78];
    auto visit=[&](auto&& self,int stage,int base)->bool{
        if(stage==total)return true;
        const Query& row=q[stage];
        for(auto opt:*row.items){
            int p=0,k=base;
            bool ok=true;
            for(int j=0;ok&&j<row.n;j++){
                if(j==opt.sign.a||j==opt.sign.b)continue;
                while(p==opt.word.a||p==opt.word.b)p++;
                assert(p<row.m);
                u[k]=row.x[p++];v[k]=row.y[j];
                // Local equality already exact by the string index.
                for(int h=0;h<base;h++)if((v[h]==v[k])!=(u[h]==u[k])){ok=false;break;}
                k++;
            }
            if(ok&&self(self,stage+1,k))return true;
        }
        return false;
    };
    return visit(visit,0,0);
}
struct Screen{
    vector<Rows> y;
    Layer lead[2];
    vector<Layer> tail[2];
    vector<array<int,3>> count;
    explicit Screen(vector<Rows> ys):y(ys),count(y.size()){
        tail[0].resize(y.size());tail[1].resize(y.size());
        for(int w=0;w<int(y.size());w++){
            lead[y[w][0].size()==26].add(y[w][0],w);
            for(int j=1;j<=2;j++)tail[j-1][w].add(y[w][j],w);
        }
    }
    void run(const V& x,const V& cuts){
        vector<List> entries(y.size());
        for(int a=0;a+3<int(cuts.size());a++)for(int b=a+1;b+2<int(cuts.size());b++){
            int m=cuts[b]-cuts[a];if(m>28)break;
            if(m<22)continue;
            for(auto& q:entries)q.clear();
            for(int n:{24,26})if(abs(n-m)<=2)
                lead[n==26].scan(x.data()+cuts[a],m,n,[&](int w,Item e){entries[w].push_back(e);});
            for(int w=0;w<int(y.size());w++)if(!entries[w].empty()){
                Query path[3]={{int(y[w][0].size()),m,x.data()+cuts[a],y[w][0].data(),&entries[w]}};
                count[w][0]++;
                auto next=[&](auto&& self,int j,int lo)->void{
                    int n=y[w][j].size();
                    for(int hi=lo+1;hi+2-j<int(cuts.size());hi++){
                        int t=cuts[hi]-cuts[lo];if(t>n+2)break;
                        if(t<n-2)continue;
                        List ls;
                        tail[j-1][w].scan(x.data()+cuts[lo],t,n,[&](int,Item e){ls.push_back(e);});
                        if(ls.empty())continue;
                        path[j]={n,t,x.data()+cuts[lo],y[w][j].data(),&ls};
                        if(!compatible(path,j+1))continue;
                        count[w][j]++;
                        if(j==1)self(self,j+1,hi);
                    }
                };
                next(next,1,b);
            }
        }
    }
};
void stress(){
    for(int j=0;j<24;j++){
        Rows y(3);V x,cuts{0};
        int h=0;
        for(int i=0;i<3;i++){
            int n=i==0&&j%2?24:26,m=n+(j+i)%5-2;
            int k=max(m,n)-2;
            for(int t=0;t<k;t++){
                x.push_back(h+j);y[i].push_back((h+j)%83);h++;
            }
            for(int t=k;t<m;t++)x.push_back(100+t);
            for(int t=k;t<n;t++)y[i].push_back((h+t+5)%83);
            cuts.push_back(x.size());
        }
        Screen s({y});s.run(x,cuts);
        assert(s.count[0][2]==1);
        for(int i=0;i<int(x.size());i++)x[i]=i%3;
        s.run(x,cuts);
        assert(s.count[0][2]==1);
    }
}
V read(){int n;cin>>n;V x(n);for(int&v:x)cin>>v;assert(cin);return x;}
int main(){
    init();stress();
    int n;cin>>n;
    vector<Rows> y(n);
    for(auto& row:y)for(int j=0;j<3;j++)row.push_back(read());
    Screen test(y);
    for(int code=0;code<16;code++){
        fill(test.count.begin(),test.count.end(),array<int,3>{});
        for(int r=0;r<50;r++){
            V cuts=read(),x=read();
            assert(cuts.back()==int(x.size())&&*max_element(x.begin(),x.end())<10000);
            test.run(x,cuts);
        }
        for(auto d:test.count)cout<<d[0]<<" "<<d[1]<<" "<<d[2]<<"\n";
        cout.flush();
    }
}
