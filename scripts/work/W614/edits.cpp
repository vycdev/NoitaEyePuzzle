// Quotient state: previous multiplier ratio. Minimize changes to given source.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
struct Arc {int x,v,w;};
constexpr int inf=20000;
using Layer=array<int,40>;
int m[40],unit[82],M[64][29],inverseM[64][29];
struct Graph {
    int root;
    vector<Arc> arcs;
    Graph(int n,int a,int b,bool same,bool reverse){
        root=unit[M[a][0]*inverseM[b][0]%82];
        for(int v=0;v<40;v++)for(int x=0;x<n;x++){
            int y=m[v]*x%82;
            if(y>=29||(same && x!=y))continue;
            int w=unit[M[a][x]*inverseM[b][y]%82];
            arcs.push_back({x,v,w});
        }
        if(reverse)sort(arcs.begin(),arcs.end(),[](Arc p,Arc q){
            return p.w!=q.w?p.w<q.w:p.x<q.x;
        });
    }
    int solve(const vector<int>& text,bool reverse,vector<int>* record=nullptr){
        Layer prev,tmp;
        prev.fill(reverse?0:inf);prev[root]=0;
        vector<Layer> choice;
        if(record)choice.resize(text.size());
        for(int t=0;t<text.size();t++){
            int x=text[reverse?text.size()-1-t:t];
            tmp.fill(inf);
            if(reverse){
                for(auto e:arcs)tmp[e.v]=min(tmp[e.v],prev[e.w]+(e.x!=x));
            }else if(!record){
                for(auto e:arcs)tmp[e.w]=min(tmp[e.w],prev[e.v]+(e.x!=x));
            }else{
                for(auto e:arcs)if(prev[e.v]+(e.x!=x)<tmp[e.w]){
                    tmp[e.w]=prev[e.v]+(e.x!=x);
                    choice[t][e.w]=e.v*32+e.x;
                }
            }
            prev=tmp;
        }
        if(reverse)return prev[root];
        int state=min_element(prev.begin(),prev.end())-prev.begin(),best=prev[state];
        if(record){
            record->resize(text.size());
            for(int t=int(text.size())-1;t>=0;t--){
                int c=choice[t][state];
                (*record)[t]=c%32;state=c/32;
            }
            assert(state==root);
        }
        return best;
    }
};
int main(int argc,char**argv){
    bool reverse=argc>1;
    int j=0;
    for(int u=1;u<82;u+=2)if(u!=41){unit[u]=j;m[j++]=u;}
    for(int a=0;a<64;a++)for(int p=0;p<29;p++){
        int u=m[((a/8+1)*p+a%8)%40];
        M[a][p]=u;
        int v=1;while(v*u%82!=1)v++;
        inverseM[a][p]=v;
    }
    int n,count,lo,hi;
    while(cin>>n>>count>>lo>>hi){
        vector<vector<int>> bodies(count);
        for(auto& row:bodies){int len;cin>>len;row.resize(len);for(int&v:row)cin>>v;}
        for(int a=lo;a<hi;a++)for(int same=0;same<2;same++){
            int arg=-1,best=inf;
            for(int b=0;b<64;b++){
                if(a==b){cout<<"-1 ";continue;}
                Graph g(n,a,b,same,reverse);
                int total=0;
                for(auto&row:bodies)total+=g.solve(row,reverse);
                cout<<total<<" ";
                if(total<best){best=total;arg=b;}
            }
            cout<<"\n";
            if(!reverse){
                Graph g(n,a,arg,same,false);
                int check=0;
                for(auto&row:bodies){
                    vector<int> out;
                    check+=g.solve(row,false,&out);
                    for(int x:out)cout<<x<<" ";
                }
                assert(check==best);
                cout<<"\n";
            }
            if(double(clock())/CLOCKS_PER_SEC>1200)return 2;
        }
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
