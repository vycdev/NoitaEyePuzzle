// G conditional. Reintroduce every original prefix and bar, require
// simultaneous 37-pool private feasibility, count pair compatibility.
#define W727_CLASS_ONLY
#include "reverse.cpp"
#ifdef RETURN
using Solver=ClassSearch;
#else
using Solver=Search;
#endif

struct PanelData {
    int prev,hit;
    Word word;
    Graph suffix;
    void load(const Tape& tape,int i){
        suffix.fill(0);
#ifdef RETURN
        int start=i;
        for(size_t u=0;u<word.size();++u){
            int x=word[u];
            while(i<int(tape.v.size()) && tape.v[i]!=x){
                int y=tape.v[i++];
                if(u && y!=word[u-1]){
                    suffix[y]|=bit(x);
                    suffix[x]|=bit(y);
                }
            }
            assert(i<int(tape.v.size()) && i-start<WAIT);
            if(!u) hit=i;
            ++i;
            start=i;
        }
#else
        hit=tape.hit(i,word[0]);
        i=hit+1;
        for(size_t u=1;u<word.size();++u){
            int x=word[u],j=tape.hit(i,x);
            B mask=tape.interval(i,j,word[u-1]);
            suffix[x]|=mask;
            for(B m=mask;m;m&=m-1) suffix[low(m)]|=bit(x);
            i=j+1;
        }
#endif
    }
    void add(Graph& g,int d,const Tape& tape)const{
        for(int x=0;x<n;++x) g[x]|=suffix[x];
        int x=word[0];
#ifdef RETURN
        for(int j=d;j<hit;++j){
            int y=tape.v[j];
            if(y!=prev){
                g[y]|=bit(x);
                g[x]|=bit(y);
            }
        }
#else
        B mask=tape.interval(d,hit,prev);
        g[x]|=mask;
        for(B m=mask;m;m&=m-1) g[low(m)]|=bit(x);
#endif
    }
    void check(int d,const Tape& tape,const int c[])const{
        int bar=prev;
        for(int x:word){
            int start=d;
            while(tape.v[d]==bar || c[tape.v[d]]!=c[x]) ++d;
            assert(d-start<WAIT && tape.v[d]==x);
            ++d;
            bar=x;
        }
    }
};

struct Job {
    Tape tape;
    int k;
    vector<PanelData> panels;
    bool possible(int d,int a,int b){
        Graph g{};
        panels[a].add(g,d,tape);
        if(b>=0) panels[b].add(g,d,tape);
        auto it=cache.find(g);
        if(it!=cache.end() && it->second.state[k]!=unset)
            return it->second.state[k]==yes;
        Solver solver(g,k,CAP);
        auto result=solver.solve();
        if(result==unknown){cerr<<"UNKNOWN branch cap"<<endl;exit(4);}
        if(result==no){
            Checker{g,solver.log,k}.check(solver.seed);
            if(solver.log.empty()) ++stats.clique;else ++stats.cover;
        }else{
            for(int i=0;i<n;++i) for(B m=g[i];m;m&=m-1)
                assert(solver.painted[i]!=solver.painted[low(m)]);
            panels[a].check(d,tape,solver.painted);
            if(b>=0) panels[b].check(d,tape,solver.painted);
            ++stats.witness;
        }
        if(!solver.log.empty()) cache[g].state[k]=result;
        stats.branches+=solver.log.size();
        stats.peak=max(stats.peak,U(solver.log.size()));
        return result==yes;
    }
    int length(int l,int r,int a,int b){
        if(!possible(r-1,a,b)) return 0;
        if(possible(l,a,b)) return r-l;
        int x=l,y=r-1;
        while(y>x+1){
            int m=(x+y)/2;
            if(possible(m,a,b)) y=m;
            else x=m;
        }
        return r-y;
    }
    void run(int limit){
        int count=panels.size();
        vector<int> pairs(count*(count-1)/2+1);
        for(int l=0;l<limit;){
            if(double(clock())/CLOCKS_PER_SEC>=1150) exit(3);
            int r=limit;
            for(auto& panel:panels){
                panel.load(tape,l);
                r=min(r,panel.hit+1);
            }
            int width=r-l;
            for(int a=0;a<count && width;++a) width=length(r-width,r,a,-1);
            pairs[0]+=width;
            if(width){
                int edge=0;
                for(int a=0;a<count;++a) for(int b=a+1;b<count;++b)
                    pairs[++edge]+=length(r-width,r,a,b);
            }
            l=r;
        }
        for(int c:pairs) cout<<c<<" ";
        cout<<stats.cover<<" "<<stats.witness<<" "<<stats.peak<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
};

int main(){
    ios::sync_with_stdio(false);
    int size,m,limit,num;
    while(cin>>n>>size>>m>>limit>>num){
        assert(num==1);
        if(n<83) cache.clear();
        stats={};
        Job job;
        job.tape.v.resize(size);
        for(auto& x:job.tape.v) cin>>x;
        job.tape.index();
        cin>>job.k;
        job.panels.resize(m);
        for(auto& p:job.panels){
            int len;
            cin>>p.prev>>len;
            p.word.resize(len);
            for(auto& x:p.word) cin>>x;
            assert(p.prev!=p.word[0] && adjacent_find(p.word.begin(),p.word.end())==p.word.end());
        }
        job.run(limit);
    }
}
