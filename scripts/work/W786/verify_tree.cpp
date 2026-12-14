// Second route to verify a rejection: from each pair of visits at the same
// clock derive two implications. Maintain explicit lists of equal nodes.
#define PROOF_ONLY
#include "clocks.cpp"

namespace Checker {
struct Rule {int other,left,right;};
vector<Rule> watch[R+F];
int label[R+F];
vector<int> members[R+F];
vector<pair<int,int>> joins, pending;
int cursor;
void imply(int x,int y,int u,int v){
    if(u==v)return;
    if(x==y)pending.emplace_back(u,v);
    else{
        watch[x].push_back({y,u,v});
        watch[y].push_back({x,u,v});
    }
}
void backtrack(size_t size){
    while(joins.size()>size){
        auto [x,y]=joins.back();joins.pop_back();
        for(int i:members[y])label[i]=y;
        members[x].resize(members[x].size()-members[y].size());
    }
}
bool conflict(){
    while(!pending.empty()){
        auto [a,b]=pending.back();pending.pop_back();
        int x=label[a],y=label[b];
        if(x==y)continue;
        if(members[x].size()<members[y].size())swap(x,y);
        if(x<n)for(int u:members[x])for(int v:members[y])
            if(group[u]==group[v])return true;
        joins.emplace_back(x,y);
        for(int v:members[y]){
            for(auto rule:watch[v])if(label[rule.other]==x)
                pending.emplace_back(rule.left,rule.right);
            label[v]=x;
            members[x].push_back(v);
        }
    }
    return false;
}
void branch(){
    assert(cursor<int(Imply::tree.size()));
    int u=Imply::tree[cursor++];
    if(conflict()){assert(u==-1);return;}
    assert(0<=u && u<n);
    for(int a:Imply::anchor){
        // The generator elides an immediate collision within one triple.
        bool collision=false;
        for(int x:members[label[a]])for(int y:members[label[u]])
            if(group[x]==group[y] && x!=y)collision=true;
        if(collision)continue;
        size_t mark=joins.size();
        pending.clear();pending.emplace_back(u,a);
        branch();
        backtrack(mark);
    }
}
void run(){
    joins.clear();pending.clear();cursor=0;
    for(int i=0;i<R+k*k;i++){
        label[i]=i;members[i].assign(1,i);watch[i].clear();
    }
    for(int t=late+j+1;t<L;t++){
        vector<pair<int,int>> points;
        for(int p=0;p<panels;p++){
            auto &y=ys[p];
            if(t>=int(y.size()))continue;
            int a=y[t],b=y[t-j-1],c=y[t-j];
            if(a==n || b==n || c==n)continue;
            int z=R+k*group[b]+group[c];
            for(auto [r,w]:points){
                imply(a,r,z,w);
                imply(z,w,a,r);
            }
            points.emplace_back(a,z);
        }
    }
    if(Imply::tree[0]!=-1){
        int a=Imply::anchor[0],b=Imply::anchor[1],c=Imply::anchor[2];
        assert(a!=b && a!=c && b!=c && group[a]==group[b] && group[b]==group[c]);
    }
    branch();
    assert(cursor==int(Imply::tree.size()));
}
}

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    double spent[2]={},budget;
    cin>>budget;
    int forced;
    while(cin>>n>>j>>late>>panels>>forced){
        assert(n<=R && panels<=9 && forced==-1);
        k=n/3;d=-1;
        for(int i=0;i<n;i++)cin>>group[i];
        for(int i=0;i<panels;i++){
            int size;cin>>size;assert(size<=L);
            ys[i].resize(size);
            for(auto &x:ys[i])cin>>x;
        }
        int status=-1;
        nodes=0;
        Imply::tree.clear();
        double start=cpu();
        deadline=start+min(0.075,budget-spent[0]);
        try{
            if(deadline<=start || spent[1]>=budget)throw Capped{};
            status=Imply::solve();
        }catch(Capped&){status=-1;}
        spent[0]+=cpu()-start;
        if(!status){
            assert(Imply::tree.size());
            double t=cpu();
            Checker::run();
            spent[1]+=cpu()-t;
        }
        cout<<status<<" 1 "<<nodes<<" "<<Imply::tree.size()<<" "<<spent[0]<<" "<<spent[1]<<endl;
    }
}
