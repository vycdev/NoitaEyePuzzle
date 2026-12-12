#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using M=uint64_t;
M bit(int i){return M(1)<<i;}
int pc(M m){return __builtin_popcountll(m);}
bool pricing=false;
struct Rule {
    M mask;
    int start,t,x,t2,x2;
    int cost()const{return x2==-2?3:(t>=0)+(pricing && t2>=0);}
};
struct Event {int g,prev;vector<int> last;};
vector<Event> events[9];
unordered_map<M,Rule> options[9];
vector<Rule> bypanel[9];
unordered_map<M,int> visited[9];
int ord[]={4,5,7,2,6,8,1,0,3};
int code,cap,rev,limit,best=10,winner=-1;
M bank;
Rule picks[9],solution[9];
long long tested,checked,nodes,peak,entries;
void expand(int p,Rule r,const vector<M>&gaps,int idx){
    if(pc(r.mask)>cap)return;
    for(int i=idx;i<int(gaps.size());i++)if(!(r.mask&gaps[i])){
        for(M g=gaps[i];g;g&=g-1){
            auto v=r;v.mask|=g&-g;
            expand(p,v,gaps,i+1);
        }
        return;
    }
    auto &d=options[p];
    auto it=d.find(r.mask);
    if(it==d.end() || it->second.cost()>r.cost())d[r.mask]=r;
}

void compute(int p,int start,int fault,int delta,int fault2=-1,int delta2=0){
    ++tested;
    int s=start,t=0,end[192];
    vector<M> gaps;
    vector<int> piles[2];
    M mask=0;
    for(auto &e:events[p]){
        int a=e.prev,q=(code>>(2*(3-(2*s+(a>=0)))))&3;
        if(t==fault)q=rev?(q+delta)%4:q^delta;
        if(t==fault2)q=rev?(q+delta2)%4:q^delta2;
        int b=0,f=0,k=0;
        if(!rev){
            for(int j:e.last)b+=end[j];
            f=int(e.last.size())-b;
            if(a>=0)k=end[a]?b:f;
        }else{
            if(a<0){f=piles[0].size();b=piles[1].size();}
            else{
                auto &pile=piles[end[a]];
                auto it=find(pile.begin(),pile.end(),e.g);
                assert(it!=pile.end());
                k=it-pile.begin();
                pile.erase(it);
            }
            piles[q/2].insert(piles[q/2].begin(),e.g);
        }
        if(a>=0){
            mask|=bit(min(k,82-k));
            if(pc(mask)>cap)return;
        }else{
            M g=bit(1+min({41,82-b,82-f}))-bit(min(f,b));
            if(!(mask&g))gaps.push_back(g);
        }
        end[t++]=q/2;s=q%2;
    }
    expand(p,{mask,start,fault,delta,fault2,delta2},gaps,0);
}

void join(int i,M used,int cost){
    if(cost>=best || (limit==2 && winner>=0))return;
    if(i==9){
        best=cost;winner=code;bank=used;
        copy(picks,picks+9,solution);
        return;
    }
    auto &memo=visited[i];
    auto it=memo.find(used);
    if(it!=memo.end()){
        if(it->second<=cost)return;
        it->second=cost;
    }else{
        memo.emplace(used,cost);
        if(++entries>5000000){cout<<"CAP"<<endl;exit(2);}
    }
    ++nodes;
    int p=ord[i];
    for(auto v:bypanel[p]){
        if(cost+v.cost()>=best)break;
        ++checked;
        if(pc(used|v.mask)>cap)continue;
        picks[p]=v;
        join(i+1,used|v.mask,cost+v.cost());
        // Later choices cost at least this much. Extra points never help
        // since a later panel can still add them when they are required.
        if((used&v.mask)==v.mask)break;
    }
}
void load_events(){
    if(rev){swap(ord[0],ord[1]);swap(ord[2],ord[3]);}
    for(auto &v:events){
        int n;cin>>n;
        int last[256];fill(last,last+256,-1);
        for(int t=0;t<n;t++){
            int g;cin>>g;
            Event e{g,last[g],{}};
            for(int j:last)if(j>last[g])e.last.push_back(j);
            v.push_back(e);
            last[g]=t;
        }
    }
}
void evaluate_table(){
        entries=0;
        for(int p=0;p<9;p++){
            options[p].clear();bypanel[p].clear();visited[p].clear();
            for(int s=0;s<2;s++){
                compute(p,s,-1,0);
                if(limit)for(int t=0;t<int(events[p].size());t++)
                    for(int delta=1;delta<4;delta++){
                        compute(p,s,t,delta);
                        if(limit==2 || limit==4 || limit==5)for(int u=t+1;u<int(events[p].size());u++)
                            for(int x=1;x<4;x++)compute(p,s,t,delta,u,x);
                    }
            }
            for(auto &kv:options[p])bypanel[p].push_back(kv.second);
            if(limit==5)bypanel[p].push_back({0,0,0,0,0,-2});
            if(limit==3)bypanel[p].push_back({0,0,0,0,0,0});
            auto &a=bypanel[p];
            sort(a.begin(),a.end(),[](Rule x,Rule y){
                if(x.cost()!=y.cost())return x.cost()<y.cost();
                if(pc(x.mask)!=pc(y.mask))return pc(x.mask)<pc(y.mask);
                return x.mask<y.mask;
            });
        }
        join(0,0,0);
        peak=max(peak,entries);
}
#ifndef TOTAL
int main(int argc,char**argv){
    cap=atoi(argv[1]);rev=atoi(argv[2]);limit=atoi(argv[3]);
    load_events();
    for(int i=0;i<256;i++){
        code=rev?255-i:i;
        if(limit==2){
            // Complement output ends, rename states, or do both.
            int renamed=((code&15)<<4 | (code>>4))^85;
            int lo=min({code,code^170,renamed,renamed^170});
            int hi=max({code,code^170,renamed,renamed^170});
            if(code!=(rev?hi:lo))continue;
        }
        evaluate_table();
        if(!best || (limit==2 && winner>=0))break;
    }
    cout<<best<<" "<<winner<<" "<<bank<<" "<<tested<<" "<<checked<<" "<<nodes<<" "<<peak<<endl;
    if(winner>=0)for(auto x:solution){
        cout<<x.start<<" "<<x.t<<" "<<x.x;
        if(limit==2)cout<<" "<<x.t2<<" "<<x.x2;
        cout<<endl;
    }
}
#endif
