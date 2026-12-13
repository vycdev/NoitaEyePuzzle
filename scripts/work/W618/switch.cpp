#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using Row=vector<int>;
Row readrow(){
    int n;cin>>n;Row x(n);for(int& v:x)cin>>v;return x;
}
Row vowel;
struct Line{
    Row raw,forms[10];
    unsigned atLeast[136]={};
    int nv=0;
    Line(Row x):raw(x){
        int freq[32]={};Row rails[2];
        for(int v:x){
            atLeast[++freq[v]]|=1u<<v;
            nv+=vowel[v];rails[vowel[v]].push_back(v);
        }
        for(int a=0;a<8;++a)for(int b=0;b<2;++b){
            Row z=rails[(a/4)^b];
            if(a&(1<<b))reverse(z.begin(),z.end());
            forms[a].insert(forms[a].end(),z.begin(),z.end());
        }
        forms[8]=x;reverse(x.begin(),x.end());forms[9]=x;
    }
};
struct Book{
    vector<Line> lines;
    Row ids,cols;
    void add(Row x){
        for(int j=0;j<int(x.size());j++){ids.push_back(lines.size());cols.push_back(j);}
        lines.emplace_back(x);
    }
};
struct Query{
    int m;
    Row x,prev,next,rep;
    Query(Row q):m(q.size()),x(q),prev(m,-1),next(m,-1){
        int last[83];fill_n(last,83,-1);
        for(int i=0;i<m;i++){
            int h=x[i],j=last[h];prev[i]=j;
            if(j>=0){next[j]=i;rep.push_back(i);}
            last[h]=i;
        }
    }
};
struct Window{
    const Book& b;
    const Query& q;
    int s,base,n,lo[12],hi[12],choice[12],klass[135];
    // For line a with choice c, incompatible choices in all earlier lines.
    unsigned ban[12][2];
    Window(const Book& book,const Query& query,int start):b(book),q(query),s(start){
        base=b.ids[s];n=b.ids[s+q.m-1]-base+1;assert(n<=12);
        for(int i=0;i<n;++i){
            lo[i]=i?hi[i-1]:0;
            hi[i]=min(q.m,lo[i]+int(b.lines[base+i].raw.size())-b.cols[s+lo[i]]);
            ban[i][0]=ban[i][1]=0;
        }
        assert(hi[n-1]==q.m);
    }
    int id(int t){return b.ids[s+t]-base;}
    int status(int t,int c){
        auto& line=b.lines[b.ids[s+t]];
        int col=b.cols[s+t];
        return c?col<line.nv:col>=int(line.raw.size())-line.nv;
    }
    bool clauses(){
        for(int t:q.rep){
            int u=q.prev[t],a=id(t),d=id(u);
            for(int c=0;c<2;++c)for(int k=0;k<2;++k)
                if(status(t,c)!=status(u,k))ban[a][c]|=1u<<(2*d+k);
        }
        return solve(0,0);
    }
    bool solve(int i,unsigned selected){
        if(i==n)return true;
        for(int c=0;c<2;c++){
            unsigned z=selected|(1u<<(2*i+c));
            if(!(z&ban[i][c]) && solve(i+1,z))return true;
        }
        return false;
    }
    bool direct(int i){
        if(i==n)return true;
        for(int c=0;c<2;++c){
            bool ok=true;
            for(int t=lo[i];t<hi[i];t++){
                klass[t]=vowel[b.lines[base+i].forms[4*c][b.cols[s+t]]];
                if(q.prev[t]>=0 && klass[q.prev[t]]!=klass[t]){ok=false;break;}
            }
            if(ok && direct(i+1))return true;
        }
        return false;
    }
    bool enough(){
        unsigned possible[83]={};int total[83]={},last[83]={};
        for(int t=0;t<q.m;t++){
            int h=q.x[t];
            if(q.prev[t]<0)possible[h]=~0u;
            if(last[h]!=id(t)+1){last[h]=id(t)+1;total[h]=0;}
            possible[h]&=b.lines[base+id(t)].atLeast[++total[h]];
            if(!possible[h])return false;
        }
        for(int t:q.rep){
            unsigned bits=possible[q.x[t]];
            for(int j=q.prev[t];j!=-1;j=q.prev[j]){
                for(int c=0;c<2;c++){
                    bool ok=false;
                    for(unsigned z=bits;z;z&=z-1)if(vowel[__builtin_ctz(z)]==status(j,c)){ok=true;break;}
                    if(!ok)ban[id(j)][c]|=1u<<(2*id(j)+c);
                }
            }
        }
        return solve(0,0);
    }
    int at(int t){return b.lines[base+id(t)].forms[choice[id(t)]][b.cols[s+t]];}
    bool ten(int i,bool back){
        if(i<0||i==n)return true;
        for(int a=0;a<10;a++){
            choice[i]=a;bool ok=true;
            for(int t=lo[i];t<hi[i];t++){
                int j=back?q.next[t]:q.prev[t];
                if(j>=0 && at(t)!=at(j)){ok=false;break;}
            }
            if(ok && ten(i+(back?-1:1),back))return true;
        }
        return false;
    }
    int test(){
        bool pass=clauses();assert(pass==direct(0));
        if(!pass)return 0;
        if(!enough())return 1;
        bool hit=ten(0,false);assert(hit==ten(n-1,true));
        return 2+hit;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();
    vector<Query> queries;
    for(int p=0;p<9;p++)queries.emplace_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    int v=find(vowel.begin(),vowel.end(),1)-vowel.begin();
    int c=find(vowel.begin(),vowel.end(),0)-vowel.begin();
    Book toy;toy.add({c,v});Query bad({0,0});
    assert(Window(toy,bad,0).test()==0);
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;
        while(count--)b.add(readrow());
        Row planted;
        int line=0;
        for(auto& z:b.lines){
            auto& w=z.forms[4*(line%2)+line%4];line++;
            planted.insert(planted.end(),w.begin(),w.end());
        }
        int start=r%3==0?0:r%3==1?int(planted.size())/2:int(planted.size())-135;
        Query pos(Row(planted.begin()+start,planted.begin()+start+135));
        assert(Window(b,pos,start).test()==3);
        for(int p=0;p<9;p++){
            auto& q=queries[p];int counts[4]={},first[4]={};
            for(int s=0;s+q.m<=int(b.ids.size());s++){
                int k=Window(b,q,s).test();
                if(!counts[k]++)first[k]=s;
            }
            cout<<r/50<<" "<<r%50+1<<" "<<p;
            for(int i=0;i<4;i++)cout<<" "<<counts[i]<<" "<<first[i];
            cout<<"\n";
        }
    }
    assert(cin);
}
