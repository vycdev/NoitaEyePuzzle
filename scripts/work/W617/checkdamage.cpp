// Second computation of all K damaged-wire minima. Rooted trees are rebuilt
// by slot simulation, and each dynamic program also produces an attaining
// substitution pattern, verified by ordinary forward FIFO decryption.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Costs=array<int,83>;
struct Replay {
    string word,d;
    char f;
    Row y;
    vector<Row> kids;
    vector<Costs> price;
    int left,right;

    Replay(string word0,string d0,char f0,const Row& row)
        :word(word0),d(d0),f(f0),y(row),kids(7+y.size()),price(7+y.size()){
        Row ids={0,1,2,3,4,5,6};
        for(int i=0;i<int(y.size());i++){
            int p=ids[d[i%4]-'1'];
            kids[p].push_back(i+7);
            ids.erase(ids.begin());
            ids.push_back(i+7);
        }
    }

    // price[node][v] is remaining subtree cost once feedback v is fixed.
    void visit(int node){
        auto& table=price[node];
        table.fill(0);
        for(int child:kids[node]){
            if(child>=right+7)continue;
            visit(child);
            const auto& cost=price[child];
            int observed=y[child-7];
            int alphabet=child<left+7?83:30;
            if(f=='y'){
                // Downstream cost of an edited wire: sliding minimum on
                // cyclic intervals of allowed child states.
                int queue[166],lo=0,hi=0;
                for(int r=0;r<82+alphabet;r++){
                    while(hi>lo&&cost[queue[hi-1]%83]>=cost[r%83])hi--;
                    queue[hi++]=r;
                    int u=r+1-alphabet;
                    if(u<0)continue;
                    while(queue[lo]<u)lo++;
                    int v=cost[queue[lo]%83]+1;
                    if((observed+83-u)%83<alphabet)v=min(v,cost[observed]);
                    table[u]+=v;
                }
            }else{
                // In x mode the best charged branch is constant across
                // parent values. Only intact transitions can reduce it.
                int cap=*min_element(cost.begin(),cost.begin()+alphabet)+1;
                for(int& v:table)v+=cap;
                for(int x=0;x<alphabet;x++){
                    int u=(observed+83-x)%83;
                    table[u]-=max(0,cap-cost[x]);
                }
            }
        }
    }
    void realize(int node,int h,Row& trial){
        int total=0;
        for(int child:kids[node]){
            if(child>=right+7)continue;
            int k=child-7,best=999,selected=-1;
            for(int x=0;x<(k<left?83:30);x++){
                int b=(h+x)%83;
                int v=f=='x'?x:b;
                int z=price[child][v]+(b!=y[k]);
                if(z<best){best=z;selected=v;trial[k]=b;}
            }
            total+=best;
            realize(child,selected,trial);
        }
        assert(total==price[node][h]);
    }
    int solve(int i,int w,bool witness=false){
        left=i;right=i+w;
        int cost=0;
        for(int j=0;j<7;j++){
            visit(j);
            cost+=price[j][word[j]%83];
        }
        if(witness){
            Row trial=y,q(word.begin(),word.end());
            for(int j=0;j<7;j++)realize(j,q[j]%83,trial);
            int edits=0;
            for(int t=0;t<int(trial.size());t++){
                edits+=trial[t]!=y[t];
                int x=(166+trial[t]-q[d[t%4]-'1'])%83;
                if(t>=left&&t<right)assert(x<30);
                q.erase(q.begin());
                q.push_back(f=='x'?x:trial[t]);
            }
            assert(edits==cost);
        }
        return cost;
    }
};
int main(){
    int packets,settings;
    cin>>packets>>settings;
    int windows=0,certificates=0;
    for(int i=0;i<packets;i++){
        vector<Row> wire(9);
        Row lens;
        for(auto& row:wire){
            int n;cin>>n;row.resize(n);for(int& x:row)cin>>x;lens.push_back(n);
        }
        sort(lens.rbegin(),lens.rend());
        for(int j=0;j<settings;j++){
            string word,d;
            char f;
            cin>>word>>f>>d;
            vector<Replay> forests;
            for(auto& b:wire)forests.emplace_back(word,d,f,b);
            for(int w:lens){
                int expected;cin>>expected;
                int got=1000;
                bool attained=false;
                for(auto& tree:forests){
                    for(int t=int(tree.y.size())-w;t>=0;t--){
                        int score=tree.solve(t,w);
                        got=min(got,score);
                        if(!attained&&score==expected){
                            assert(tree.solve(t,w,true)==expected);
                            attained=true;
                        }
                        windows++;
                    }
                }
                assert(attained&&got==expected);
                certificates++;
            }
        }
    }
    cout<<windows<<" "<<certificates<<endl;
}
