#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <bitset>
#include <numeric>
using namespace std;
using Row=vector<int>;
using Mask=bitset<256>;
Row vowel;
Row readrow(){
    int n;cin>>n;Row x(n);for(int& v:x)cin>>v;return x;
}
struct Line{
    int n;
    vector<Row> forms;
    Mask full,plain;
    vector<array<Mask,32>> has;
    vector<vector<Mask>> eq;
    Line(Row x):n(x.size()),has(n),eq(n,vector<Mask>(n)){
        assert(6*n<=256);
        for(int a=0;a<6;a++){
            Row u;
            if(a<4){
                for(int c=1;c>=0;c--){
                    Row rail;
                    for(int v:x)if(vowel[v]==c)rail.push_back(v);
                    if(a&(1<<c))reverse(rail.begin(),rail.end());
                    u.insert(u.end(),rail.begin(),rail.end());
                }
            }else{
                u=x;
                if(a==5)reverse(u.begin(),u.end());
            }
            int nv=0;for(int v:x)nv+=vowel[v];
            for(int j=0;j<n;j++){
                int k=forms.size();forms.push_back(u);
                full.set(k);if(j==0 || (a<4 && j==nv))plain.set(k);
                for(int i=0;i<n;++i){
                    has[i][u[i]].set(k);
                    for(int h=0;h<i;h++) if(u[h]==u[i])eq[i][h].set(k);
                }
                rotate(u.begin(),u.begin()+1,u.end());
            }
        }
    }
};
struct Book{
    vector<Line> lines;
    Row ids,cols;
    void add(Row x){
        for(int j=0;j<int(x.size());++j){ids.push_back(lines.size());cols.push_back(j);}
        lines.emplace_back(x);
    }
};
struct Query{
    int m;
    Row prev,rep;
    Query(Row q):m(q.size()),prev(m,-1){
        int last[83];fill_n(last,83,-1);
        for(int i=0;i<m;i++){
            int h=q[i],j=last[h];prev[i]=j;
            if(j>=0)rep.push_back(i);
            last[h]=i;
        }
    }
};
struct Edge{int other,col,remote;};
struct Window{
    const Book& b;
    const Query& q;
    int s,base,n,degree[12];
    Edge edges[12][135];
    Mask dom[12];
    Window(const Book& book,const Query& query,int start):b(book),q(query),s(start){
        base=b.ids[s];n=b.ids[s+q.m-1]-base+1;assert(n<=12);
    }
    bool init(){
        for(int i=0;i<n;i++){dom[i]=b.lines[base+i].full;degree[i]=0;}
        for(int t:q.rep){
            int u=q.prev[t],a=b.ids[s+t]-base,d=b.ids[s+u]-base;
            int c=b.cols[s+t],h=b.cols[s+u];
            if(a==d){
                dom[a]&=b.lines[base+a].eq[c][h];
                if(dom[a].none())return false;
            }else{
                edges[a][degree[a]++]={d,c,h};
                edges[d][degree[d]++]={a,h,c};
            }
        }
        return true;
    }
    bool solve(int open,Mask* allowed){
        if(!open)return true;
        int i=-1,best=100000;
        for(int j=0;j<n;j++)if(open>>j&1){
            int cost=int(allowed[j].count())*256-degree[j];
            if(cost<best){best=cost;i=j;}
        }
        int todo=open^(1<<i);
        if(!todo)return true;
        const Line& line=b.lines[base+i];
        for(int k=0;k<int(line.forms.size());k++)if(allowed[i][k]){
            Mask next[12];copy_n(allowed,n,next);bool ok=true,linked=false;
            for(int j=0;j<degree[i];++j){
                auto e=edges[i][j];
                if(!(todo>>e.other&1))continue;
                linked=true;
                next[e.other]&=b.lines[base+e.other].has[e.remote][line.forms[k][e.col]];
                if(next[e.other].none()){ok=false;break;}
            }
            if(ok && solve(todo,next))return true;
            if(!linked)break;
        }
        return false;
    }
    bool run(bool plain){
        Mask a[12];
        for(int i=0;i<n;i++){
            a[i]=dom[i];if(plain)a[i]&=b.lines[base+i].plain;
            if(a[i].none())return false;
        }
        return solve((1<<n)-1,a);
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Query> qs;
    for(int p=0;p<9;p++)qs.emplace_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    Book toy;toy.add({0,1});toy.add({2,3});
    Query bad({1,1}),cross({1,2,1,2});
    assert(!Window(toy,bad,0).init());Window w(toy,cross,0);
    assert(w.init() && !w.run(false) && !w.run(true));
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;b.lines.reserve(count);
        while(count--)b.add(readrow());
        for(int mode=0;mode<2;mode++){
            Row planted;int j=0;
            for(auto& line:b.lines){
                int k=mode?j%6*line.n:(j%6)*line.n+(j*7+1)%line.n;
                auto& z=line.forms[k];planted.insert(planted.end(),z.begin(),z.end());j++;
            }
            int s=r%3==0?0:r%3==1?int(planted.size())/2:int(planted.size())-135;
            Query pos(Row(planted.begin()+s,planted.begin()+s+135));
            Window test(b,pos,s);assert(test.init() && test.run(mode));
        }
        for(int p=0;p<9;p++){
            auto& q=qs[p];int counts[4]={},first[4]={};
            for(int s=0;s+q.m<=int(b.ids.size());s++){
                Window a(b,q,s);
                int k=0;
                if(a.init()){
                    bool plain=a.run(true),free=a.run(false);
                    assert(!plain || free);k=1+plain+free;
                }
                if(!counts[k]++)first[k]=s;
            }
            cout<<r/50<<" "<<r%50+1<<" "<<p;
            for(int i=0;i<4;i++)cout<<" "<<counts[i]<<" "<<first[i];
            cout<<"\n";
        }
    }
    assert(cin);
}
