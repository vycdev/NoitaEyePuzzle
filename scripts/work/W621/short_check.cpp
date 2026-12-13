// Direct omission DFS. Grow A back from its lock. Then B, then the end
// of A (which has no tokens in common with B's nonlock words).
#include <algorithm>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
#include <set>
using namespace std;
struct S {
    vector<int> t,u,x,y,gw,hw;
    int pos[90]{}, inv[90]{},out[90]{};
    int j,k;
    long long anchors=0,steps=0;
    map<int,long long> hist[3];
    template<class F> void push(int v,int z,F f){
        if(pos[v]){
            if(pos[v]==z) f();
        }else if(!inv[z]){
            pos[v]=z;inv[z]=v;f();pos[v]=inv[z]=0;
        }
    }
    bool crop(int m){
        m>>=__builtin_ctz(m);
        return (m&(m+1))==0;
    }
    bool word(int m,vector<int>& g){
        for(int i=1;i<g.size();i++)if(g[i]==g[i-1]&&((m>>(i-1))&1)!=((m>>i)&1))return false;
        return true;
    }
    void endA(int i,int q,int a,int b){
        if(i==23){
            int n=__builtin_popcount(a)+__builtin_popcount(b);
            hist[2][n]++;
            if(crop(a)&&crop(b))hist[0][n]++;
            if(word(a,gw)&&word(b,hw))hist[1][n]++;
            return;
        }
        endA(i+1,q,a,b);
        if(q<x.size())push(t[i],x[q],[&](){endA(i+1,q+1,a|(1<<i),b);});
    }
    void follow(int i,int q,int a,int b,int hits){
        if(i==22){
            if(hits>=4)endA(17,j+3,a,b);
            return;
        }
        if(hits<4){
            int possible=hits;
            for(int z=i;z<22;z++)if(out[u[z]]){
                auto last=y.begin()+min(int(y.size()),q+z-i+1);
                if(find(y.begin()+q,last,pos[u[z]])!=last)possible++;
            }
            if(possible<4)return;
        }
        follow(i+1,q,a,b,hits);
        if(q<y.size())push(u[i],y[q],[&](){
            follow(i+1,q+1,a,b|(1<<i),hits+(out[u[i]]>0));
        });
    }
    void prefix(int i,int q,int mask){
        if(i<0||q<0){
            ++steps;
            follow(3,k+3,mask,7,0);
            return;
        }
        prefix(i-1,q,mask);
        push(t[i],x[q],[&](){
            out[t[i]]++;prefix(i-1,q-1,mask|(1<<i));out[t[i]]--;
        });
    }
    void check(int i){
        if(i==6){
            anchors++;
            prefix(13,j-1,7<<14);
        }else if(i<3)push(t[14+i],x[j+i],[&](){check(i+1);});
        else push(u[i-3],y[k+i-3],[&](){check(i+1);});
    }
    void run(){
        for(auto ptr:{&t,&u,&gw,&hw}){
            int n;cin>>n;ptr->resize(n);for(int& v:*ptr)cin>>v;
        }
        for(int i=17;i<t.size();i++)assert(find(u.begin()+3,u.end(),t[i])==u.end());
        vector<vector<int>> rows(9);
        for(auto& row:rows){int n;cin>>n;row.resize(n);for(int& v:row)cin>>v;}
        for(int p=0;p<9;p++)for(int q=0;q<9;q++)if(p!=q){
            x=rows[p];y=rows[q];
            for(j=0;j+3<=x.size();j++)for(k=0;k+3<=y.size();k++)check(0);
        }
        cout<<anchors<<' '<<steps<<'\n';
        for(auto& table:hist){
            for(auto [n,count]:table)cout<<n<<' '<<count<<' ';
            cout<<'\n';
        }
    }
};
int main(){
    S s;s.run();
}
