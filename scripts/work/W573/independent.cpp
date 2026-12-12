// Independent rooted rules. Each stored mask is a sufficient set of depths.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using M=uint64_t;
int pc(M m){return __builtin_popcountll(m);}
M bit(int i){return M(1)<<i;}
int m,cap,rev,tab[8],panel,order[]={4,5,7,2,6,8,1,0,3};
vector<int> packet[9];
struct Row {int before;vector<int> intervening;};
vector<Row> events[9];
unordered_map<M,int> cover[9];
vector<M> choices[9];
unordered_set<M> failed[9];
long long tables,tests[9]={};
constexpr int limit=5000000;
void store(M bank,const vector<M>&gaps,int idx,int code){
    if(pc(bank)>cap)return;
    for(int i=idx;i<int(gaps.size());i++)if(!(bank&gaps[i])){
        for(M g=gaps[i];g;g&=g-1)store(bank|(g&-g),gaps,i+1,code);
        return;
    }
    cover[panel].emplace(bank,code);
    if(cover[panel].size()>limit){cout<<"CAP"<<endl;exit(2);}
}
void evaluate(int cells){
    ++tables;
    int code=0;
    for(int i=cells-1;i>=0;i--)code=8*code+tab[i];
    int s=0,t=0,end[192]={};
    M mask=0;
    vector<M> gaps;
    vector<int> piles[2];
    for(auto &e:events[panel]){
        int g=packet[panel][t],a=e.before;
        int b=0,f=0,k=0;
        int q=tab[2*s+(a>=0)];
        if(!rev){
            for(int j:e.intervening)b+=end[j];
            f=int(e.intervening.size())-b;
            if(a>=0)k=end[a]?b:f;
        }else{
            if(a<0){f=piles[0].size();b=piles[1].size();}
            else{
                auto &v=piles[end[a]];
                auto it=find(v.begin(),v.end(),g);
                assert(it!=v.end());
                k=it-v.begin();v.erase(it);
            }
            piles[q/m].insert(piles[q/m].begin(),g);
        }
        if(a>=0){
            mask|=bit(min(k,82-k));
            if(pc(mask)>cap)return;
        }else{
            int lo=min(f,b),hi=min({41,82-b,82-f});
            M gap=bit(hi+1)-bit(lo);
            if(!(mask&gap))gaps.push_back(gap);
        }
        end[t++]=q/m;
        s=q%m;
    }
    store(mask,gaps,0,code);
}
void grow(int i,int seen){
    if(i==2*seen){evaluate(i);return;}
    int j=i^rev;
    for(int x=0;x<min(m,seen+1);x++)for(int e=0;e<1+(i!=0);e++){
        tab[j]=x+m*e;
        grow(i+1,max(seen,x+1));
    }
}
M answer[9];
bool search(int i,M bank){
    if(i==9){
        cout<<"Y "<<bank;
        for(int p=0;p<9;p++)cout<<" "<<cover[p].at(answer[p]);
        cout<<endl;
        return true;
    }
    if(failed[i].count(bank))return false;
    int p=order[i];
    if(pc(bank)==cap){
        if(cover[p].count(bank)){
            answer[p]=bank;
            return search(i+1,bank);
        }
    }
    for(M mask:choices[p]){
        tests[i]++;
        if(pc(mask|bank)>cap)continue;
        answer[p]=mask;
        if(search(i+1,mask|bank))return true;
        if((mask|bank)==bank)break;
    }
    failed[i].insert(bank);
    if(failed[i].size()>limit){cout<<"CAP"<<endl;exit(2);}
    return false;
}
void prepare(int argc,char**argv){
    m=atoi(argv[1]);cap=atoi(argv[2]);rev=atoi(argv[3]);
    assert(m<=4);
    if(rev){swap(order[0],order[1]);swap(order[2],order[3]);}
    for(panel=0;panel<9;panel++){
        int n;cin>>n;
        auto &v=packet[panel];
        v.resize(n);
        int last[256];fill(last,last+256,-1);
        for(int t=0;t<n;t++){
            int g;cin>>g;v[t]=g;
            Row e{last[g],{}};
            for(int j:last)if(j>last[g])e.intervening.push_back(j);
            last[g]=t;events[panel].push_back(e);
        }
        tables=0;grow(0,1);
        for(auto kv:cover[panel])choices[panel].push_back(kv.first);
        auto &u=choices[panel];
        sort(u.begin(),u.end(),[](M a,M b){return pc(a)!=pc(b)?pc(a)<pc(b):a<b;});
        cout<<"G "<<panel<<" "<<tables<<" "<<u.size()<<" "<<(u.empty()?99:pc(u[0]))<<endl;
    }
}
#ifndef GROUPS
int main(int argc,char**argv){
    prepare(argc,argv);
    if(!search(0,0))cout<<"N"<<endl;
    for(int j=0;j<9;j++)cout<<"T "<<j<<" "<<tests[j]<<" "<<failed[j].size()<<endl;
}
#endif
