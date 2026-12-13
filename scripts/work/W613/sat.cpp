// Small CDCL decision engine. Check every learned clause by replaying
// its unit-resolution chain, including the final empty clause.
#include <vector>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <ctime>
#include <cmath>
#include <queue>
using namespace std;
using Clause=vector<int>;
int idx(int v){return 2*abs(v)+(v<0);}
bool compact=false;
struct Sat{
    int n,head=0,level=0,conflicts=0,decisions=0;
    double inc=1;
    vector<Clause> db,watch;
    vector<int> val,lv,why,trail,seen,saved,mark;
    vector<double> score;
    priority_queue<pair<double,int>> heap;
    Sat(int n):n(n),watch(2*n+2),val(n+1),lv(n+1),why(n+1),seen(n+1),saved(n+1,-1),mark(n+1),score(n+1){}
    int eval(int v){return v>0?val[v]:-val[-v];}
    void push(int v,int cause){
        int x=abs(v);assert(!val[x]);val[x]=saved[x]=v>0?1:-1;why[x]=cause;lv[x]=level;trail.push_back(v);
    }
    int add(Clause c){
        int id=db.size();
        if(c.size()>1)for(int j=0;j<2;j++)watch[idx(c[j])].push_back(id);
        db.push_back(std::move(c));return id;
    }
    int propagate(){
        while(head<int(trail.size())){
            int bad=-trail[head++];
            auto &w=watch[idx(bad)];
            for(int j=0;j<int(w.size());){
                int id=w[j]; auto &c=db[id];
                if(c[0]==bad)swap(c[0],c[1]);
                assert(c[1]==bad);
                if(eval(c[0])==1){++j;continue;}
                int k=2;while(k<int(c.size()) && eval(c[k])<0)++k;
                if(k<int(c.size())){
                    swap(c[k],c[1]);watch[idx(c[1])].push_back(id);
                    w[j]=w.back();w.pop_back();
                }else{
                    if(eval(c[0])<0)return id;
                    push(c[0],id);++j;
                }
            }
        }
        return -1;
    }
    void back(int target){
        while(!trail.empty() && lv[abs(trail.back())]>target){
            int x=abs(trail.back());val[x]=0;trail.pop_back();
            heap.push({score[x],x});
        }
        head=trail.size();level=target;
    }
    // Replay the chain independently of assignments or levels. Each
    // resolution must have one opposite pivot and no other opposite.
    void check(int id,const vector<pair<int,int>>&chain,const Clause&out){
        int count=0;
        auto insert=[&](int v){
            int &m=mark[abs(v)]; assert(m==0 || m==v);
            if(!m){m=v;count++;}
        };
        for(int v:db[id])insert(v);
        for(auto [lit,cid]:chain){
            int x=abs(lit);
            assert(mark[x]==-lit);mark[x]=0;--count;
            bool found=false;
            for(int v:db[cid])if(v==lit)found=true;else insert(v);
            assert(found && !mark[x]);
        }
        assert(count==int(out.size()));
        for(int v:out){assert(mark[abs(v)]==v);mark[abs(v)]=0;}
    }
    void learn(int conflict){
        vector<pair<int,int>>chain;
        Clause out;int num=0;
        auto include=[&](int v){
            int x=abs(v);if(seen[x])return;
            assert(eval(v)<0);
            seen[x]=1;score[x]+=inc;
            if(lv[x]==level)++num;else out.push_back(v);
        };
        for(int v:db[conflict])include(v);
        int i=int(trail.size());
        while(num>(level?1:0)){
            int v=trail[--i];int x=abs(v);if(!seen[x])continue;
            int id=why[x];assert(id>=0);
            chain.push_back({v,id});
            seen[x]=0;--num;
            for(int u:db[id])if(u!=v)include(u);
        }
        if(level){
            assert(num==1);
            do{--i;}while(!seen[abs(trail[i])]);
            out.insert(out.begin(),-trail[i]);
        }
        check(conflict,chain,out);
        if(!level){assert(out.empty());done=true;return;}
        for(int v:out)seen[abs(v)]=0;
        int target=0;
        for(int j=1;j<int(out.size());j++)if(lv[abs(out[j])]>target){
            target=lv[abs(out[j])];swap(out[1],out[j]);
        }
        back(target);
        int first=out[0];push(first,add(std::move(out)));
        inc*=1.04;
        if(inc>1e90){
            inc*=1e-90; heap={};
            for(int x=1;x<=n;x++){score[x]*=1e-90;if(!val[x])heap.push({score[x],x});}
        }
    }
    char solve(double until,int primary){
        int conflict=-1;
        for(int i=0;i<int(db.size());++i){
            if(db[i].empty())return '-';
            for(int v:db[i])score[abs(v)]+=abs(v)<=primary?0.002:0.00001;
            if(db[i].size()==1){
                int v=db[i][0];
                if(eval(v)<0){conflict=i;break;}
                if(!eval(v))push(v,i);
            }
        }
        for(int i=1;i<=n;++i)heap.push({score[i],i});
        int restart=100,step=100;
        int original=db.size(),retired=original;
        while(true){
            if(conflict<0)conflict=propagate();
            if(conflict>=0){
                ++conflicts;
                learn(conflict);
                if(done)return '-';
                conflict=-1;
                if(compact && level && conflicts%4000==0){
                    // Forget older long learned clauses for propagation.
                    // Reason references and input clauses remain available.
                    int last=int(db.size())-4000;
                    for(auto &w:watch)w.erase(remove_if(w.begin(),w.end(),[&](int i){
                        return i>=retired && i<last && db[i].size()>6;
                    }),w.end());
                    retired=max(retired,last);
                }
                if(conflicts%512==0 && (double(clock())/CLOCKS_PER_SEC>=until || conflicts>=(compact?3000000:750000)))return '?';
                continue;
            }
            if(conflicts>=restart){
                back(0);step=min(2000,step+50);restart=conflicts+step;
            }
            while(!heap.empty() && val[heap.top().second])heap.pop();
            if(heap.empty()){
                for(auto &c:db)assert(any_of(c.begin(),c.end(),[&](int v){return eval(v)>0;}));
                return '+';
            }
            int x=heap.top().second;heap.pop();level++;decisions++;push(x*saved[x],-1);
        }
    }
    bool done=false;
};
int main(int argc,char**){
    compact=argc>1;
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,m,primary,cap;
    while(cin>>n>>m>>primary>>cap){
        double start=double(clock())/CLOCKS_PER_SEC;
        Sat s(n);
        while(m--){
            int v;Clause c;while(cin>>v && v)c.push_back(v);
            s.add(std::move(c));
        }
        char status=s.solve(start+cap,primary);
        cout<<status<<" "<<s.conflicts<<" "<<s.decisions<<" "<<double(clock())/CLOCKS_PER_SEC-start<<" ";
        if(status=='+')for(int i=1;i<=n;i++)cout<<(s.val[i]>0);
        else cout<<status;
        cout<<endl;
    }
}
