// Distances only. Never retain a path or a minimizing parameter.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Row=vector<int>;
using Costs=array<int,83>;
constexpr int INF=100000;
int cost[2][83][83], pool[83][82];

int forward_min(const Row& r,int a,int n,int metric){
    vector<Costs> d(n+1),next(n+1);
    for(auto& v:d)v.fill(INF);
    d[0][66]=0;
    int clock=0;
    for(int t=1;t<(int)r.size();t++){
        clock=(clock+17)%82;
        for(auto& v:next)v.fill(INF);
        for(int k=0;k<=min(t-1,n);k++){
            for(int p=0;p<83;p++)if(d[k][p]!=INF){
                // First k addresses repeat. The other n-k are consecutive unused letters.
                for(int i=0;i<n;i++){
                    int y=pool[p][(clock+i+(i>=k?a:0))%82];
                    int &dest=next[k+(i>=k)][y];
                    dest=min(dest,d[k][p]+cost[metric][r[t]][y]);
                }
            }
        }
        next.swap(d);
    }
    int best=INF;
    for(auto& v:d)best=min(best,*min_element(v.begin(),v.end()));
    return best;
}

int backward_min(const Row& r,int a,int n,int metric){
    vector<Costs> tail(n+1),prev(n+1);
    for(auto& v:tail)v.fill(0);
    for(int t=int(r.size())-1;t>0;--t){
        for(int p=0;p<83;p++){
            int penalty[83],rank[83];
            for(int y=0;y<83;y++){
                rank[y]=(y-(y>p)+82*100-17*t)%82;
                penalty[y]=(y!=r[t]);
                if(metric){
                    penalty[y]=0;
                    for(int f:{1,5,25})penalty[y]+=(y/f%5!=r[t]/f%5);
                }
            }
            for(int k=0;k<=min(t-1,n);k++){
                int best=INF;
                for(int y=0;y<83;y++)if(y!=p){
                    int z=rank[y];
                    if(z<k)best=min(best,penalty[y]+tail[k][y]);
                    else if(z-a>=k && z-a<n)best=min(best,penalty[y]+tail[k+1][y]);
                }
                prev[k][p]=best;
            }
        }
        prev.swap(tail);
    }
    return tail[0][66];
}

int checked(const Row& r,int a,int n,int metric){
    int f=forward_min(r,a,n,metric);
    int b=backward_min(r,a,n,metric);
    assert(f==b && f<INF);
    return f;
}

// Enumerate plaintexts over a small alphabet. Other active symbols never intervene.
vector<Row> tiny(int a,int n,int len){
    vector<Row> all;
    int count=1;
    for(int i=0;i<len;i++)count*=n;
    for(int word=0;word<count;word++){
        Row r{66},w(82,0);
        int v=word;
        for(int t=1;t<=len;t++){
            int x=v%n; v/=n;
            int z=0;
            for(int j=0;j<82;j++)
                z+=w[j]>w[x] || (w[j]==w[x] && (j+a)%82<(x+a)%82);
            int y=(z+17*t)%82;
            r.push_back(y+(y>=r.back()));
            w[x]+=1+(x+3)%9;
        }
        all.push_back(r);
    }
    return all;
}

int main(){
    auto start=clock();
    for(int x=0;x<83;x++){
        int pos=0;
        for(int y=0;y<83;y++){
            if(y!=x)pool[x][pos++]=y;
            cost[0][x][y]=x!=y;
            cost[1][x][y]=(x/25!=y/25)+(x%25/5!=y%25/5)+(x%5!=y%5);
        }
        assert(pos==82);
    }
    int tests=0;
    for(int n:{2,3,4})for(int a:{1,5,8}){
        auto all=tiny(a,n,6);
        for(int i=0;i<6;i++){
            Row r=all[i*7];
            if(i)r[1]=0; // Impossible first step for any tiny alphabet above.
            if(i>1)r[i]=(i*19)%83;
            for(int metric:{0,1}){
                int exact=INF;
                for(auto& q:all){
                    int loss=0;
                    for(int j=1;j<=6;j++)loss+=cost[metric][r[j]][q[j]];
                    exact=min(exact,loss);
                }
                assert((exact==0)==(i==0));
                assert(checked(r,a,n,metric)==exact);
                ++tests;
            }
        }
    }
    vector<Row> panels;
    for(int l:{98,102,117,101,136,123,118,119,113}){
        Row r(l);
        for(int& x:r){cin>>x;assert(cin && x>=0 && x<83);}
        assert(r[0]==66);
        panels.push_back(r);
    }
    cout<<"{\"tiny_checks\":"<<tests<<",\"bounds\":[";
    bool first=true;
    for(int n:{29,30})for(int metric:{0,1}){
        Row minima(9,INF);
        int joint=INF;
        for(int a=1;a<=8;a++){
            int sum=0;
            for(int i=0;i<9;i++){
                int loss=checked(panels[i],a,n,metric);
                minima[i]=min(minima[i],loss);
                sum+=loss;
            }
            joint=min(joint,sum);
        }
        assert(joint>=accumulate(minima.begin(),minima.end(),0));
        if(!first)cout<<",";
        first=false;
        cout<<"{\"n\":"<<n<<",\"metric\":\""<<(metric?"digit":"cell")
            <<"\",\"joint\":"<<joint<<",\"panels\":[";
        for(int i=0;i<9;i++)cout<<(i?",":"")<<minima[i];
        cout<<"]}";
    }
    cout<<"],\"cpu\":"<<double(clock()-start)/CLOCKS_PER_SEC<<"}\n";
}
