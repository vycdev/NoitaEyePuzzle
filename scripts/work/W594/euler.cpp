#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
#ifdef HALF
constexpr int CAP=2000000,BUDGET=10;
#else
constexpr int CAP=30000000,BUDGET=20;
#endif
using P=array<int,82>;
struct Task {
    P jump,deck,at;
    int plain[136],wire[136],path[136],n;
    int count[83][83]={},decode[136][83][83];
    vector<int> next[83],links[83];
    int nodes=0;
    array<int,21> curve;
    vector<vector<int>> witness;
    void finish(int dist,int cost){
        if(path[n-1]!=wire[n-1]) return;
        if(dist>curve[cost]){
            curve[cost]=dist;
            witness[cost].assign(path,path+n);
        }
    }
    void physical(int i,int dist,int cost){
        if(cost>BUDGET || nodes>CAP) return;
        ++nodes;
        if(i==n) return finish(dist,cost);
        int p=path[i-1];
        for(int y:next[p]) if(count[p][y]){
            int z=(y-(y>p)+30*82-17*i)%82;
            int x=at[z],w=deck[jump[x]];
            --count[p][y];
            path[i]=y;
            swap(at[z],at[w]);
            swap(deck[x],deck[jump[x]]);
            physical(i+1,dist+(y!=wire[i]),cost+(x!=plain[i]));
            swap(deck[x],deck[jump[x]]);
            swap(at[z],at[w]);
            ++count[p][y];
        }
    }
    void label(int i,int dist,int cost){
        if(nodes>CAP) return;
        ++nodes;
        if(i==n) return finish(dist,cost);
        int p=path[i-1];
        auto &v=links[p];
        for(int k=int(v.size())-1;k>=0;k--){
            int y=v[k];
            if(k && v[k-1]==y) continue;
            int z=decode[i][p][y];
            int x=at[z],err=(x!=plain[i]);
            if(cost+err>BUDGET) continue;
            int w=find(at.begin(),at.end(),jump[x])-at.begin();
            path[i]=y;
            v.erase(v.begin()+k);
            swap(at[z],at[w]);
            label(i+1,dist+(wire[i]!=y),cost+err);
            swap(at[z],at[w]);
            v.insert(v.begin()+k,y);
        }
    }
    void run(int a,int b){
        for(int i=0;i<82;i++) jump[i]=(a*i+b)%82;
        iota(deck.begin(),deck.end(),0);
        int cost=0;
        for(int i=0;i<=24;i++){
            path[i]=wire[i];
            if(!i) continue;
            int z=(wire[i]-(wire[i]>wire[i-1])+30*82-17*i)%82;
            int x=find(deck.begin(),deck.end(),z)-deck.begin();
            cost+=x!=plain[i];
            swap(deck[x],deck[jump[x]]);
        }
        for(int x=0;x<82;x++) at[deck[x]]=x;
        for(int i=25;i<n;i++){
            int p=wire[i-1],y=wire[i];
            links[p].push_back(y);
            if(!count[p][y]++) next[p].push_back(y);
        }
        curve.fill(-1);witness.resize(21);
        physical(25,0,cost);
        int first=nodes;
        auto ref=curve;
        auto saved=witness;
        for(int p=0;p<83;p++){
            sort(links[p].begin(),links[p].end());
            int z=0;
            for(int y=0;y<83;y++) if(y!=p){
                int rank=z;
                for(int i=1;i<n;i++){
                    rank=(rank+65)%82;
                    decode[i][p][y]=rank;
                }
                z++;
            }
        }
        nodes=0;
        curve.fill(-1);
        label(25,0,cost);
        cout<<first<<" "<<nodes<<"\n";
        if(max(first,nodes)<=CAP){
            assert(curve==ref);
            for(int i=0;i<=20;i++){
                cout<<curve[i];
                if(curve[i]>=0) for(int x:saved[i]) cout<<" "<<x;
                cout<<"\n";
            }
        }
    }
};
int main(){
    clock_t start=clock();
    int a,b,n;
    while(cin>>a>>b>>n){
        auto t=new Task;
        t->n=n;
        for(int i=0;i<n;i++) cin>>t->plain[i];
        for(int i=0;i<n;i++) cin>>t->wire[i];
        t->run(a,b);
        delete t;
    }
    cout<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
