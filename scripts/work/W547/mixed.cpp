#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <fstream>
#include <numeric>
#include <random>
#include <unordered_map>
#include <set>
#include <vector>
using namespace std;
using V=vector<int>;
using U=unsigned;
using H=unsigned long long;
using Rows=vector<V>;
V read(istream& f){int n;f>>n;V x(n);for(int&v:x)f>>v;assert(f);return x;}
using Key=array<int,6>; // w,r, four line cuts
V masks[29][3];
void setup(){
    for(int n=2;n<=28;n++){
        U all=(1u<<n)-1;
        masks[n][0].push_back(all);
        for(int i=0;i<n;i++){
            masks[n][1].push_back(all^(1u<<i));
            for(int j=0;j<i;j++)masks[n][2].push_back(all^(1u<<i)^(1u<<j));
        }
    }
}
// Forward canonical first-use ordinals. Replay with predecessor distances
// from the right. Hash equality is only a filter, checked on raw values.
template<bool back> H pattern(const int* x,U mask){
    static int tag[10000],last[10000],id;
    ++id;
    int k=0;
    H h=0;
    for(int j=1;mask;j++){
        int i=back?31-__builtin_clz(mask):__builtin_ctz(mask);
        mask^=1u<<i;
        int v=x[i];
        if(back){
            h=h*37+(tag[v]==id?j-last[v]:0);
            last[v]=j;
        }else{
            if(tag[v]!=id)last[v]=++k;
            h=h*41+last[v];
        }
        tag[v]=id;
    }
    return h;
}
struct Match{U src,tgt;};
using List=vector<Match>;
template<bool back> struct Index{
    unordered_map<H,vector<pair<int,U>>> table;
    void add(const V& y,int m,int label){
        int n=y.size(),len=max(n,m)-2;
        for(U mask:masks[n][n-len])table[pattern<back>(y.data(),mask)].emplace_back(label,mask);
    }
    template<class F> void find(const int* x,int m,int n,F report)const{
        int len=max(n,m)-2;
        for(U mask:masks[m][m-len]){
            auto it=table.find(pattern<back>(x,mask));
            if(it!=table.end())for(auto [w,t]:it->second)report(w,Match{mask,t});
        }
    }
};
template<bool back> bool combine(const array<const int*,3>& x,const Rows& y,const array<const List*,3>& options){
    int u[80],v[80];
    for(auto ptr:options)if(ptr->empty())return false;
    // Distinct counts on any union of rows must be able to agree.
    for(int subset:{7,3,5,6}){
        int sx=0,sy=0,dx=0,dy=0;
        V a,b;
        for(int i=0;i<3;i++)if(subset>>i&1){
            auto first=options[i]->front();
            U m=0;
            for(auto q:*options[i])m|=q.src;
            // Never assume a suppressed source slot can enter a solution.
            while(m){
                int h=__builtin_ctz(m);m&=m-1;
                a.push_back(x[i][h]);sx++;
            }
            b.insert(b.end(),y[i].begin(),y[i].end());sy+=y[i].size();
            dx+=__builtin_popcount(first.src);dy+=__builtin_popcount(first.tgt);
        }
        sort(a.begin(),a.end());sort(b.begin(),b.end());
        int ua=unique(a.begin(),a.end())-a.begin(),ub=unique(b.begin(),b.end())-b.begin();
        if(ua-(sx-dx)>ub || ub-(sy-dy)>ua)return false;
    }
    int order[3]={0,1,2};
    if(back)reverse(order,order+3);
    stable_sort(order,order+3,[&](int a,int b){return options[a]->size()<options[b]->size();});
    auto dfs=[&](auto&& self,int stage,int n)->bool{
        if(stage==3)return true;
        int row=order[stage];
        for(auto [a,b]:*options[row]){
            bool ok=true;
            int k=n;
            while(a&&ok){
                int i=back?31-__builtin_clz(a):__builtin_ctz(a);
                int j=back?31-__builtin_clz(b):__builtin_ctz(b);
                a^=1u<<i;b^=1u<<j;
                u[k]=x[row][i];v[k]=y[row][j];
                if(back){
                    int h=k-1,t=k-1;
                    while(h>=0&&u[h]!=u[k])h--;
                    while(t>=0&&v[t]!=v[k])t--;
                    ok=h==t;
                }else for(int h=0;h<k;h++)if((u[h]==u[k])!=(v[h]==v[k])){ok=false;break;}
                k++;
            }
            if(ok&&self(self,stage+1,k))return true;
        }
        return false;
    };
    return dfs(dfs,0,0);
}
struct Out{
    array<long long,3> counts{}; // geometry, middle candidate, full
    set<Key> hits;
};
template<bool back> struct Test{
    Index<back> center[5];
    vector<array<Index<back>,5>> side[2];
    vector<Rows> ys;
    Test(vector<Rows> rows):ys(rows){
        for(int h=0;h<2;h++)side[h].resize(ys.size());
        for(int w=0;w<int(ys.size());w++)for(int d=-2;d<=2;d++){
            center[d+2].add(ys[w][1],26+d,w);
            for(int h=0;h<2;h++)side[h][w][d+2].add(ys[w][h*2],ys[w][h*2].size()+d,w);
        }
    }
    void run(const V& x,const V& cuts,int r,vector<Out>& out){
        int n=cuts.size()-1;
        V ix(x.size()+1,-1);
        for(int i=0;i<=n;i++)ix[cuts[i]]=i;
        vector<List> mid(ys.size());
        for(int b=1;b<n;b++)for(int d=-2;d<=2;d++){
            int m=26+d;
            if(cuts[b]+m>=int(x.size()))continue;
            int c=ix[cuts[b]+m];if(c<0)continue;
            for(auto& q:mid)q.clear();
            center[d+2].find(x.data()+cuts[b],m,26,[&](int w,Match q){mid[w].push_back(q);});
            for(int w=0;w<int(ys.size());w++){
                int nl=ys[w][0].size(),nr=ys[w][2].size();
                for(int l=nl-2;l<=nl+2;l++){
                    if(cuts[b]<l)continue;
                    int a=ix[cuts[b]-l];if(a<0)continue;
                    List left;bool tested=false;
                    for(int t=nr-2;t<=nr+2;t++){
                        if(cuts[c]+t>int(x.size()))continue;
                        int e=ix[cuts[c]+t];if(e<0)continue;
                        auto& stats=out[w].counts;
                        stats[0]++;
                        if(mid[w].empty())continue;
                        stats[1]++;
                        if(!tested){
                            side[0][w][l-nl+2].find(x.data()+cuts[a],l,nl,[&](int,Match q){left.push_back(q);});
                            tested=true;
                        }
                        if(left.empty())continue;
                        List right;
                        side[1][w][t-nr+2].find(x.data()+cuts[c],t,nr,[&](int,Match q){right.push_back(q);});
                        if(right.empty())continue;
                        if(combine<back>({x.data()+cuts[a],x.data()+cuts[b],x.data()+cuts[c]},
                                         ys[w],{&left,&mid[w],&right})){
                            stats[2]++;out[w].hits.insert({w,r,a,b,c,e});
                        }
                    }
                }
            }
        }
    }
};
template<bool back> bool simple(Rows x,Rows y){
    List opts[3];
    for(int i=0;i<3;i++){
        Index<back> index;
        index.add(y[i],x[i].size(),0);
        index.find(x[i].data(),x[i].size(),y[i].size(),[&](int,Match q){opts[i].push_back(q);});
    }
    return combine<back>({x[0].data(),x[1].data(),x[2].data()},y,{opts,opts+1,opts+2});
}
bool brute(const Rows& x,const Rows& y,int row,V a,V b){
    if(row==3)return true;
    int m=x[row].size(),n=y[row].size();
    for(int u=1;u<(1<<m);u++)if(__builtin_popcount(u)>=m-2)
    for(int v=1;v<(1<<n);v++)if(__builtin_popcount(v)>=n-2&&__builtin_popcount(v)==__builtin_popcount(u)){
        V s=a,t=b;
        for(int i=0;i<m;i++)if(u>>i&1)s.push_back(x[row][i]);
        for(int i=0;i<n;i++)if(v>>i&1)t.push_back(y[row][i]);
        bool ok=true;
        for(int i=a.size();i<int(s.size());i++)for(int j=0;j<i;j++)if((s[i]==s[j])!=(t[i]==t[j]))ok=false;
        if(ok&&brute(x,y,row+1,s,t))return true;
    }
    return false;
}
void controls(){
    mt19937 gen(547);
    for(int j=0;j<300;j++){
        Rows x(3),y(3);
        for(auto q:{&x,&y})for(auto& line:*q){
            line.resize(3+gen()%3);
            for(auto&v:line)v=gen()%4;
        }
        bool ok=brute(x,y,0,{},{});
        assert(simple<true>(x,y)==ok&&simple<false>(x,y)==ok);
    }
    for(int j=0;j<24;j++){cerr<<"plant "<<j<<endl;
        Rows y(3);V x,cuts{0};
        int h=0;
        for(int i=0;i<3;i++){
            int n=i==0&&j%2?24:26,m=n+(j+i)%5-2;
            int k=max(m,n)-2;
            for(int t=0;t<k;t++){
                x.push_back((h+j)%17);y[i].push_back((h+j)%17+10);h++;
            }
            for(int t=k;t<m;t++)x.push_back(100+t);
            for(int t=k;t<n;t++)y[i].push_back(30+t);
            while(cuts.back()+5<=int(x.size())-3)cuts.push_back(cuts.back()+5);
            cuts.push_back(x.size());
        }
        for(int bad=0;bad<=1;bad++){
            if(bad)for(int i=0;i<int(x.size());i++)x[i]=i%3;
            vector<Out> f(1),b(1);
            Test<false> forward({y});Test<true> backward({y});
            forward.run(x,cuts,1,f);backward.run(x,cuts,1,b);
            assert(f[0].hits==b[0].hits && bool(f[0].hits.size())==!bad);
        }
    }
}
int main(){
    setup();controls();cerr<<"controls OK"<<endl;
    ifstream f("generated/work_W547/free.in");
    Rows eye;vector<Rows> ys;
    for(int i=0;i<9;i++)eye.push_back(read(f));
    int m,h;f>>m;cin>>h;assert(m==h);
    for(int i=0;i<m;i++){
        int p,a,n;f>>p>>a>>n;
        Rows rows;
        for(int j=0;j<3;j++){
            int width;cin>>width;
            rows.emplace_back(eye[p].begin()+a,eye[p].begin()+a+width);a+=width;
        }
        ys.push_back(rows);
        int groups;cin>>groups;while(groups--)read(cin);
    }
    Test<false> forward(ys);Test<true> backward(ys);
    for(int z=0;z<4;z++){
        vector<vector<Out>> stats(4,vector<Out>(m));
        for(int r=1;r<=50;r++){
            if(r%5==1)cerr<<z<<" runo "<<r<<endl;
            V lens=read(cin),cuts{0};
            for(int n:lens)cuts.push_back(cuts.back()+n);
            V x(cuts.back());
            for(int k=0;k<2;k++){
                for(int&v:x)cin>>v;
                assert(cin);
                for(int rev=0;rev<2;rev++){
                    if(rev)for(int i=0;i<int(lens.size());i++)reverse(x.begin()+cuts[i],x.begin()+cuts[i+1]);
                    vector<Out> a(m),b(m);
                    forward.run(x,cuts,r,a);
                    backward.run(x,cuts,r,b);
                    for(int i=0;i<m;i++){
                        assert(a[i].hits==b[i].hits&&a[i].counts==b[i].counts);
                        for(int j=0;j<3;j++)stats[k*2+rev][i].counts[j]+=a[i].counts[j];
                    }
                }
            }
        }
        for(auto& group:stats)for(auto& row:group){
            for(auto v:row.counts)cout<<v<<" ";
            cout<<endl;
        }
    }
}
