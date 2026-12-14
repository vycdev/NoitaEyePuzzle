#include "domain.hpp"
#pragma push_macro("main")
#undef main
#define main memory_main
#include "memory.cpp"
#undef main
#pragma pop_macro("main")
#include <cmath>

struct Stream{
    Word seed;
    Word draw(){seed=mix(seed);return seed;}
    int index(int n){assert(n>0);return draw()%n;}
};
struct Schedule{
    const Problem& q;
    Suffix s;
    Stream rng;
    vector<Wire> members,kids,affected;
    Wire conflict,where,errors,value;
    int score=0,proposed=0;
    Schedule(const Problem& problem,int t,Word seed):
        q(problem),s(q),rng{seed},members(6889),kids(q.N),affected(q.N),
        where(6889,-1),errors(6889),value(q.N){
        s.time[0]=t;
        for(int v:q.edges){
            int p=q.parent[v];
            kids[p].push_back(v);
            affected[v].push_back(v);
            affected[p].push_back(v);
            if(p) affected[q.parent[p]].push_back(v);
            s.time[v]=s.time[p]+pick(q.allowed(v,s.time[p]),3,rng.draw());
            proposed++;
            attach(v);
        }
    }
    void update(int w,int delta){
        if(!delta) return;
        score+=delta;
        errors[w]+=delta;
        assert(errors[w]>=0 && score>=0);
        if(!errors[w]){
            int k=where[w]; assert(k>=0);
            conflict[k]=conflict.back();
            where[conflict[k]]=k;
            conflict.pop_back();where[w]=-1;
        }else if(where[w]<0){
            where[w]=conflict.size();
            conflict.push_back(w);
        }
    }
    void attach(int v){
        int p=q.parent[v];
        int r=q.a.rank(q.x[v],s.time[p]);
        int prev=p?q.a.rank(q.x[p],s.time[q.parent[p]]):0;
        int word=s.word[v]=83*prev+r;
        value[v]=s.time[v]-s.time[p];
        auto& m=members[word];
        int delta=0;
        for(int x:m) delta+=value[x]!=value[v];
        update(word,delta);
        m.push_back(v);
    }
    void release(int v){
        int word=s.word[v];
        auto& m=members[word];
        auto p=find(m.begin(),m.end(),v);assert(p!=m.end());
        *p=m.back();m.pop_back();
        int delta=0;
        for(int x:m) delta-=value[x]!=value[v];
        update(word,delta);
    }
    void tryMove(double heat,int limit){
        int w=conflict[rng.index(conflict.size())];
        auto& m=members[w];
        int v=m[rng.index(m.size())],other=0;
        for(int x:m) if(value[x]!=value[v]){other=x;break;}
        assert(other);
        int mode=rng.index(16),first=v;
        if(mode<2) first=q.parent[v];
        else if(mode>=4){
            int j=rng.index(mode>=12?7:4);
            while(j-- && q.parent[first]) first=q.parent[first];
        }
        if(!first) first=v;
        Wire path={first};
        if(mode>=12){
            int n=2+rng.index(10);
            while(int(path.size())<n && kids[path.back()].size()==1)
                path.push_back(kids[path.back()][0]);
        }
        Wire newTimes,oldTimes;
        int u=s.time[q.parent[first]];
        for(int node:path){
            if(proposed==limit) return;
            proposed++;
            int l=0,h=q.a.K;
            if(node==path.back()) for(int child:kids[node]){
                l=max(l,s.time[child]-u-q.a.K);
                h=min(h,s.time[child]-u);
            }
            if(h<l) return;
            Wide options=q.allowed(node,u)&span(l,h);
            if(!options) return;
            int k;
            if(mode<4){
                k=node==v?value[other]:s.time[v]-value[other]-u;
                if(k<l || k>h || !(options>>k&1)) return;
            }else k=pick(options,3,rng.draw());
            u+=k;
            oldTimes.push_back(s.time[node]);
            newTimes.push_back(u);
        }
        if(newTimes==oldTimes) return;
        int previous=score;
        Wire changed=affected[first];
        for(size_t j=1;j<path.size();j++) for(int x:affected[path[j]])
            if(find(changed.begin(),changed.end(),x)==changed.end()) changed.push_back(x);
        auto replace=[&](const Wire& times){
            for(int x:changed) release(x);
            for(size_t j=0;j<path.size();j++) s.time[path[j]]=times[j];
            for(int x:changed) attach(x);
        };
        replace(newTimes);
        if(score>previous && (rng.draw()>>11)*0x1.0p-53>=exp((previous-score)/heat))
            replace(oldTimes);
    }
    bool run(int limit){
        while(score && proposed<limit){
            double heat=.10+.72*(1.-double(proposed)/limit);
            tryMove(heat,limit);
        }
        assert((score==0)==conflict.empty());
        return score==0;
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forward(1),backward(-1);
    ifstream input("generated/work_W724/pair.log");
    string tag;int id,l,h,rounds,prev=-1,n=0;
    double elapsed;
    unique_ptr<Problem> q;
    Count cost=0;
    while(input>>id>>l>>h>>tag>>rounds>>elapsed){
        if(tag.find('?')==string::npos) continue;
        auto& b=list.at(id);
        if(id!=prev){
            auto& o=b.dr==1?fw:bw;
            auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
            q=make_unique<Problem>(o,requests(rec,b.id,rec.lines),bank);
            prev=id;
        }
        for(int t=l;t<=h;t++) if(tag[t-l]=='?'){
            if(cpu()>=deadline){
                cout<<"cap "<<n<<' '<<cost<<' '<<cpu()<<endl;
                return 0;
            }
            Schedule run(*q,t,724ULL^Word(t)<<20^Word(id)<<40);
            bool ok=run.run(150000);
            n++;cost+=run.proposed;
            if(ok){
                auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
                int repeats=run.s.verify(b.dr==1?forward:backward,rec.lines,b.id,bank,2,t);
                cout<<"pass "<<n<<' '<<cost<<' '<<cpu()<<' '<<q->edges.size()<<' '<<repeats<<endl;
                return 0;
            }
            if(n%250==0) cout<<"progress "<<n<<' '<<cost<<' '<<cpu()<<endl;
        }
    }
    cout<<"end "<<n<<' '<<cost<<' '<<cpu()<<endl;
}
