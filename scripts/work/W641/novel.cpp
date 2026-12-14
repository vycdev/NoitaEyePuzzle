// Count compatibility only. Last three letter codes suffice after case folding.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Row=vector<int>;
using Costs=unordered_map<int,int>;
bool grams[810000],ok[83];
int code[83];
Row allowed;

int solve(const Row& y,const Row& a,const Row& b,int budget,bool inverse) {
    // Inverse mode packs letters oldest-first in base 30. Forward mode
    // uses a shift register with the latest code in the highest five bits.
    Costs cur,next;
    cur[66*83+66]=0;
    int visited=0;
    for(int t=0;t<(int)y.size();t++){
        int prev=t?y[t-1]:66;
        if((visited+=cur.size())>5000000) return -1;
        next.clear();
        for(auto& entry:cur){
            int d=entry.first,history=d/6889,pp=d%6889;
            int p=pp/83,q=pp%83,count=history%4,h=history/4;
            int off=(a[t]*p+b[t]*q)%83;
            for(int j=0;j<(inverse?2:(int)allowed.size());j++){
                int x;
                if(inverse){
                    x=((j?prev:y[t])+83-off)%83;
                    if(!ok[x]) continue;
                }else{
                    x=allowed[j];
                    int r=(off+x)%83;
                    if(r!=y[t] && r!=prev) continue;
                }
                int cost=entry.second,g=code[x],tail;
                if(!g){
                    if(count==3) continue;
                    tail=history+1;
                }else if(inverse){
                    if(h>=900 && !grams[30*h+g]) ++cost;
                    tail=4*((30*h+g)%27000);
                }else{
                    int left=h&31,middle=(h>>5)&31,right=h>>10;
                    if(left && !grams[27000*left+900*middle+30*right+g]) ++cost;
                    tail=4*((h>>5)|(g<<10));
                }
                if(cost>budget) continue;
                int key=6889*tail+83*q+x;
                auto pair=next.emplace(key,cost);
                if(!pair.second) pair.first->second=min(cost,pair.first->second);
            }
        }
        if(next.empty()) return t;
        cur.swap(next);
    }
    return y.size();
}

int main(){
    for(int& v:code) cin>>v;
    int m;
    cin>>m;
    while(m--){int z;cin>>z;grams[z]=true;}
    cin>>m;
    allowed.resize(m);
    for(int& v:allowed){cin>>v;ok[v]=true;}
    int n,budget,all;
    while(cin>>n>>budget>>all){
        Row y(n),u(n),v(n);
        for(int& val:y) cin>>val;
        string a="CORPUSHERMETICUM",b="HERMETICMUSEUM";
        int jobs=0;
        for(int sw=0;sw<2;sw++,swap(a,b))
        for(int i=0;i<(int)a.size();i++) for(int h:{1,-1})
        for(int j=0;j<(int)b.size();j++) for(int k:{1,-1}){
            if(jobs && !all) continue;
            for(int t=0;t<n;t++){
                u[t]=a[(i+2240+h*t)%a.size()]-64;
                v[t]=b[(j+2240+k*t)%b.size()]-64;
            }
            int left=solve(y,u,v,budget,true);
            int right=solve(y,u,v,budget,false);
            assert(left==right);
            cout<<left<<' ';
            ++jobs;
        }
        cout<<endl;
    }
}
