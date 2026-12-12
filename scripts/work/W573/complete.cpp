#define TOTAL
#include "update.cpp"
#include <map>
#include <array>
using namespace std;

int omitted;
int sideAt[192];
int firstState;
vector<array<int,3>> edits;
vector<pair<int,int>> gaps;
map<M,array<Rule,9>> candidates;
long long visits=0;
M full=0;
vector<int> piles[2];
bool walk(int t,int s,M mask,int left){
    visits++;
    if(t==int(events[omitted].size())){
        if(left)return false;
        auto work=gaps;
        sort(work.begin(),work.end());
        for(auto [h,l]:work)if(!(mask&(bit(h+1)-bit(l))))mask|=bit(h);
        if(pc(mask)>cap)return false;
        full=mask;
        return true;
    }
    auto &e=events[omitted][t];
    int b=0;
    int index=0;
    if(rev){
        if(e.prev>=0){
            auto &v=piles[sideAt[e.prev]];
            auto it=find(v.begin(),v.end(),e.g);
            assert(it!=v.end());
            index=it-v.begin();
        }
        b=piles[1].size();
    }else for(int j:e.last)b+=sideAt[j];
    int f=rev?int(piles[0].size()):int(e.last.size())-b;
    bool added=false;
    if(e.prev>=0){
        int k=rev?index:(sideAt[e.prev]?b:f);
        mask|=bit(min(k,82-k));
        if(pc(mask)>cap)return false;
    }else{
        int lo=min(b,f),hi=min({41,82-b,82-f});
        if(!(mask&(bit(hi+1)-bit(lo)))){
            if(pc(mask)==cap)return false;
            gaps.emplace_back(hi,lo);added=true;
        }
    }
    if(rev&&e.prev>=0){
        auto &v=piles[sideAt[e.prev]];
        v.erase(v.begin()+index);
    }
    int q=code>>(2*(3-(2*s+(e.prev>=0))))&3;
    int need=int(events[omitted].size())-t==left;
    for(int x=need;x<=(left?3:0);x++){
        int v=rev?(q+x)%4:q^x;
        if(x)edits.push_back({t,q,v});
        sideAt[t]=v/2;
        if(rev)piles[v/2].insert(piles[v/2].begin(),e.g);
        if(walk(t+1,v%2,mask,left-(x!=0)))return true;
        if(rev)piles[v/2].erase(piles[v/2].begin());
        if(x)edits.pop_back();
    }
    if(rev&&e.prev>=0){
        auto &v=piles[sideAt[e.prev]];
        v.insert(v.begin()+index,e.g);
    }
    if(added)gaps.pop_back();
    return false;
}
bool complete(M mask){
    for(firstState=0;firstState<2;firstState++){
        gaps.clear();edits.clear();piles[0].clear();piles[1].clear();
        if(walk(0,firstState,mask,3))return true;
    }
    return false;
}
void collect(int i,M used,int cost){
    if(cost>7)return;
    if(i==9){
        assert(cost==7);
        auto &v=candidates[used];
        copy(picks,picks+9,v.begin());
        return;
    }
    int p=ord[i];
    if(p==omitted){collect(i+1,used,cost);return;}
    auto &memo=visited[i];
    auto it=memo.find(used);
    if(it!=memo.end()&&it->second<=cost)return;
    if(it==memo.end()&&++entries>5000000)exit(2);
    memo[used]=cost;
    for(auto x:bypanel[p]){
        if(cost+x.cost()>7)break;
        if(pc(used|x.mask)>cap)continue;
        picks[p]=x;
        collect(i+1,used|x.mask,cost+x.cost());
        if((used&x.mask)==x.mask)break;
    }
}
int main(int argc,char **argv){
    rev=atoi(argv[1]);code=atoi(argv[2]);cap=27;pricing=true;
    load_events();
    omitted=atoi(argv[3]);
    M fixed=stoull(argv[4]);
    bool yes=complete(fixed);
    cout<<"F "<<yes<<" "<<visits<<endl;
    if(!yes){
        limit=4;best=1;evaluate_table();
        for(int p:ord){
            for(auto &v:visited)v.clear();
            omitted=p;entries=0;candidates.clear();
            collect(0,0,0);
            cout<<"G "<<omitted<<" "<<entries<<" "<<candidates.size()<<endl;
            for(auto &[mask,record]:candidates){
                cout<<"M "<<mask<<endl;
                if(mask==fixed && omitted==atoi(argv[3]))continue;
                if(!complete(mask))continue;
                cout<<"S "<<omitted;
                for(auto x:record)cout<<" "<<x.start<<" "<<x.t<<" "<<x.x<<" "<<x.t2<<" "<<x.x2;
                cout<<endl;
                yes=true;break;
            }
            if(yes)break;
        }
    }
    cout<<"C "<<yes<<" "<<visits;
    if(yes){
        cout<<" "<<full<<" "<<firstState;
        for(auto a:edits)for(int x:a)cout<<" "<<x;
    }
    cout<<endl;
}
