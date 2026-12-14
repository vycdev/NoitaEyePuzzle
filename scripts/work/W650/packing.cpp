#define PACKING
#include "tuples.cpp"
#include <chrono>
using Clock=chrono::steady_clock;
struct Block {T pos;int j;};
vector<Block> blocks;
int used_[10],best,chosen[10];
bool stop;
vector<vector<int>> edges;
int mult(int j){return j==2?3:j==8?2:1;}
void pack(int lo,int depth){
    if(stop)return;
    if(++nodes>5000000){stop=true;return;}
    best=max(best,depth);
    if(depth==10)return;
    for(int z=lo;z<int(blocks.size());z++){
        int j=blocks[z].j;
        if(used_[j]==mult(j))continue;
        bool fit=true;
        for(int p=0;p<depth&&fit;p++){
            auto& prev=blocks[chosen[p]];
            for(int i=0;i<9;i++){
                int a=blocks[z].pos[i],b=prev.pos[i];
                if(a<b+(n[i]+9-prev.j)/10 && b<a+(n[i]+9-j)/10){fit=false;break;}
            }
        }
        if(fit){chosen[depth]=z;used_[j]++;pack(z+1,depth+1);used_[j]--;}
    }
}
void clique(int depth,vector<int> active){
    if(stop)return;
    if(++nodes>5000000){stop=true;return;}
    best=max(best,depth);
    while(int(active.size())+depth>best){
        int z=active.back();active.pop_back();
        vector<int> next;
        set_intersection(active.begin(),active.end(),edges[z].begin(),edges[z].end(),back_inserter(next));
        clique(depth+1,next);
    }
}
void certify(){
    stop=false;best=nodes=0;
    pack(0,0);
    int val=stop?-1:best;
    cout<<" "<<val<<" "<<nodes;
    // Independent graph represents each named column explicitly.
    vector<Block> copy;
    for(auto& row:blocks)for(int j=0;j<mult(row.j);j++)copy.push_back({row.pos,row.j+j});
    vector<int> active;
    edges.clear();edges.resize(copy.size());
    for(int z=0;z<int(copy.size());z++){
        active.push_back(z);
        for(int y=0;y<z;y++){
            if(copy[y].j==copy[z].j)continue;
            bool ok=true;
            for(int i=0;i<9;i++){
                int a=copy[z].pos[i],b=copy[y].pos[i];
                int d=a<b?copy[z].j:copy[y].j;
                if(abs(a-b)<int((n[i]-1-d)/10+1)){ok=false;break;}
            }
            if(ok)edges[z].push_back(y);
        }
    }
    stop=false;best=nodes=0;
    clique(0,active);
    cout<<" "<<(stop?-1:best)<<" "<<nodes;
    if(!stop&&val>=0)assert(val==best);
}
int main(){
    auto start=Clock::now();
    for(int p=0;p<2;p++){
        int raw[9][135];
        for(int i=0;i<9;i++){
            cin>>n[i];for(int t=0;t<n[i];t++)cin>>raw[i][t];
        }
        if(!p){
            // Supplied plants include an explicit compatible disjoint set.
            blocks.clear();
            for(int j=0;j<10;j++){
                T pos;
                for(int i=0;i<9;i++)cin>>pos[i];
                int rep=j==9?8:(j==3||j==4?2:j);
                blocks.push_back({pos,rep});
                for(int i=0;i<9;i++){
                    int length=(n[i]+9-j)/10;
                    for(int t=0;t<n[i];t++)c[i][t]=raw[i][t];
                    h[i]=length;
                }
                tuple_=pos;k=30;assert(valid(8));
            }
            cout<<"0 30 10";certify();assert(best==10);cout<<endl;continue;
        }
        for(int a=1;a<=41;a++)for(k=30;k<=45;k+=15){
            if(chrono::duration<double>(Clock::now()-start).count()>240)return 0;
            for(int i=0;i<9;i++)for(int t=0;t<n[i];t++)c[i][t]=raw[i][t]*a%83;
            for(int x=0;x<83;x++){
                allow_[x]=0;
                for(int d=0;d<k;d++)allow_[x]|=M(1)<<((x+83-d)%83);
            }
            int tot[2]={};bool capped=false;
            State root;root.fill((M(1)<<83)-1);
            blocks.clear();
            for(int j:{0,1,2,5,6,7,8}){
                profile=j;vector<T> first;
                for(int alt=0;alt<2;alt++){
                    for(int i=0;i<9;i++)build(i,alt);
                    attempts=0;okay.clear();
                    bool done=visit(0,root,alt);
                    tot[alt]+=attempts;
                    if(!done)capped=true;
                    sort(okay.begin(),okay.end());
                    if(!alt)first=okay;else if(!capped)assert(first==okay);
                }
                for(auto& x:first)blocks.push_back({x,j});
            }
            cout<<a<<" "<<k<<" "<<blocks.size();
            if(!capped&&blocks.size()<5000)certify();
            else cout<<" -1 0 -1 0";
            cout<<" "<<tot[0]<<" "<<tot[1]<<endl;
        }
    }
}
