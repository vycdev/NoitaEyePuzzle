#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <chrono>
using namespace std;
using V=vector<int>;
using Prediction=array<int,5>;
struct Prefix {
    bool taken[83]{};
    Prediction q;
    bool test(const V& x,int i,int lo,bool split,const int* upper) {
        if(i==10)return true;
        static const int which[10]={-1,0,-1,1,-1,2,-1,-1,3,4};
        int pos=(split&&i==4)?1:which[i];
        if(pos>=0){
            if(split&&i==4)lo++;
            for(int j=lo;j<=upper[i];j++)if(x[j]==q[pos])
                return test(x,i+1,j+1,split,upper);
            return false;
        }
        // Latest possible future forced slots bound the search from
        // the right. Earlier positions carrying the same fresh rank dominate.
        int last=upper[i];
        bool tried[83]{};
        for(int j=lo;j<=last;j++)if(!taken[x[j]]&&!tried[x[j]]){
            tried[x[j]]=taken[x[j]]=true;
            bool ok=test(x,i+1,j+1,split,upper);
            taken[x[j]]=false;
            if(ok)return true;
        }
        return false;
    }
};
int main(){
    auto start=chrono::steady_clock::now();
    int n,m;cin>>n>>m;
    vector<vector<Prefix>> groups(n);
    for(auto& g:groups){
        int k;cin>>k;
        g.resize(k);
        for(auto& p:g){
            for(int& v:p.q)cin>>v;
            for(int j=0;j<18;j++){int v;cin>>v;p.taken[v]=true;}
        }
    }
    V x(m);
    while(cin>>x[0]){
        for(int j=1;j<m;j++)cin>>x[j];
        int a=0,b=0,c=0;
        for(auto& g:groups){
            // Greedy necessary condition on the five common positions.
            const int pos[5]={1,3,5,8,9};
            int k=-1,l=-1;
            for(int i=0;i<5;i++){
                k+=pos[i]-l;l=pos[i];
                while(k<m && x[k]!=g[0].q[i])k++;
                if(k>=m)break;
            }
            if(k>=m)continue;
            int upper[2][10]{};
            for(int z=0;z<2;z++){
                const int idx[]={-1,0,-1,1,-1,2,-1,-1,3,4};
                int v=m;
                for(int j=9;j>=0;j--){
                    int r=(z&&j==4)?1:idx[j];
                    v-=1+(z&&j==3);
                    if(r>=0)while(v>=0 && x[v]!=g[0].q[r])v--;
                    upper[z][j]=v;
                }
            }
            int wins=0;
            for(auto& p:g){
                if(p.test(x,0,0,false,upper[0])||p.test(x,0,0,true,upper[1]))wins++;
            }
            a+=wins>0;b+=wins;c++;
        }
        cout<<a<<" "<<b<<" "<<c<<"\n";
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
