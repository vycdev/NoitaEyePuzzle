// Quotient by a common relabeling of the two decks. Edge pruning only.
// Search even when the shared-label test alone already certifies a negative.
#include <iostream>
#include <ctime>
#include <unordered_map>
#include <vector>
#include <string>
using namespace std;
struct Node { string p; int pred,action; };
int main(){
    clock_t start=clock();
    string id,keys[64];
    for(int x=0;x<82;x++) id.push_back(x);
    int m=0;
    for(int a:{2,3,5,7,9,11,13,17}) for(int b=1;b<=8;b++){
        for(int x=0;x<29;x++) keys[m].push_back((a*x+b)%82);
        ++m;
    }
    int i,j;
    while(cin>>i>>j){
        vector<int> left;
        int right[29];
        for(int k=0;k<29;k++){int u; cin>>u;if(u) left.push_back(k);}
        for(int &v:right) cin>>v;
        vector<Node> q={{id,-1,-1}};
        unordered_map<string,int> seen;
        seen[id]=0;
        int result=0;
        string witness;
        for(int a=0;a<(int)q.size() && !result;a++){
            string p=q[a].p;
            for(int x:left){
                int y=p[x];
                if(y>=29 || !right[y]) continue;
                int u=keys[i][x], v=keys[j][y];
                int k=p.find(char(v));
                swap(p[x],p[k]);
                swap(p[x],p[u]);
                if(p==id){
                    if(a!=0){
                        result=1;
                        witness.push_back(x);
                        for(int h=a;h;h=q[h].pred) witness.push_back(q[h].action);
                        break;
                    }
                } else if(!seen.count(p)){
                    if(q.size()==50000){result=-1;break;}
                    seen[p]=q.size();
                    q.push_back({p,a,x});
                }
                swap(p[x],p[u]);
                swap(p[x],p[k]);
            }
        }
        cout<<i<<" "<<j<<" "<<result<<" "<<q.size();
        for(auto it=witness.rbegin();it!=witness.rend();it++) cout<<" "<<int(*it);
        cout<<"\n";
    }
    cerr<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
