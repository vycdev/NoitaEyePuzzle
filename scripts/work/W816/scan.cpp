// W816. Reuse W804 for two independent tables on opposite sides of the graph.
#include "difference.hpp"
#include <map>
#include <set>
using namespace std;
#ifdef CACHE
#include "replay.hpp"
#else
using Replay=Checker;
#endif
using List=vector<int>;
using Matrix=vector<List>;
constexpr int M=83;
struct Observation{
    int g,h,t,y,p;
};
struct Cell{
    int m,f;
    U full;
    List deck,slot,tape;
    Matrix wires,Q,inv,physical;
    vector<vector<Observation>> groups;
    vector<int> reset;
    bool forbidden=false;
    int bias[9]{},second[9]{};
    void phase(int index){
        int shift=index==0?0:1+(index-1)/255;
        int subset=index==0?0:1+(index-1)%255;
        assert(shift<m);
        for(int p=1;p<9;p++)bias[p]=(subset&(1<<(p-1)))?shift:0;
        for(int p=1;p<9;p++){
            second[p]=subset%2?shift:0;
            subset/=2;
            assert(bias[p]==second[p]);
        }
    }
    bool omitted[160]{};
    void read(int a,int frame){
        m=a;f=frame;full=(1u<<m)-1;
        auto get=[](int n){
            List z(n);
            for(auto& x:z){int ok=scanf("%d",&x);assert(ok==1);}
            return z;
        };
        deck=get(M);tape=get(160);
        slot.resize(M);physical.resize(M);
        for(int i=0;i<M;i++){
            slot[deck[i]]=i;
            physical[i]=deck;
            physical[i].erase(find(physical[i].begin(),physical[i].end(),i));
        }
        for(int r=0;r<=m;r++){
            Q.push_back(get(82));
            List where(82,-1);
            for(int j=0;j<82;j++)where[Q[r][j]]=j;
            assert(*min_element(where.begin(),where.end())>=0);
            inv.push_back(where);
        }
        map<pair<int,int>,vector<Observation>> all;
        int n=get(1)[0];
        while(n--){
            auto w=get(get(1)[0]);
            wires.push_back(w);
            int g=f==1?deck[0]:w[2],h=-1;
            for(int i=f;i<int(w.size());i++){
#ifdef OPEN_PAIR
                if(i<f+2){omitted[i-f]=true;h=g;g=w[i];continue;}
#endif
                if(g==w[i]){
                    assert(i==f);forbidden=true;break;
                }
                int y=slot[w[i]]-(slot[w[i]]>slot[g]);
                assert(physical[g][y]==w[i]);
                if(i==f)reset.push_back(y);
                else all[{g,h}].push_back({g,h,i-f,y,int(wires.size())-1});
                h=g;g=w[i];
            }
        }
        for(auto& kv:all)groups.push_back(kv.second);
        stable_sort(groups.begin(),groups.end(),[](auto& a,auto& b){return a.size()>b.size();});
    }
    // Compute k by multiplication (search) and by accumulation (replay).
    void digits(int scale,int drift,List& k,List& second){
        int shift=0;
        for(int t=0;t<160;t++){
            k[t]=(scale*tape[t]+drift*t)%m;
            int x=shift;
            for(int r=0;r<scale;r++)x=(x+tape[t])%m;
            second[t]=x;shift=(shift+drift)%m;
        }
        assert(k==second);
    }
    using RowSet=array<U,82>;
    void tables(const List& cols,RowSet& direct,RowSet& rev){
        bool occupied[82]{};
        for(int col:cols)occupied[col]=true;
        direct.fill(0);rev.fill(0);
        for(int r=0;r<=m;r++){
            for(int y=0;y<82;y++)if(occupied[inv[r][y]])direct[y]|=1u<<r;
            for(int x:cols)rev[Q[r][x]]|=1u<<r;
        }
        assert(direct==rev);
    }
    int intersect(const RowSet& allowed,const List& k,vector<Edge>& edges,U& starts){
        if(forbidden)return -2;
        starts=(1u<<(m+1))-1;
        for(int y:reset)starts&=allowed[y];
        if(!starts)return -1;
        for(int i=0;i<int(groups.size());i++){
            auto& group=groups[i];
            U S=full;
            for(auto o:group){
                U x=allowed[o.y]&full;
                int j=(k[o.t]+bias[o.p])%m;
                S&=(x>>j)|(x<<(m-j));
            }
            if(!S)return i;
            edges.push_back({group[0].g,M+group[0].h,S});
        }
        return -3;
    }
    // Compute residues directly from a forward row check.
    U residue(const RowSet& rev,const List& k,const vector<Observation>& group){
        U allow=0;
        for(int x=0;x<m;x++){
            bool ok=true;
            for(auto o:group)if(!(rev[o.y]&(1u<<((x+k[o.t]+second[o.p])%m)))){ok=false;break;}
            if(ok)allow|=1u<<x;
        }
        return allow;
    }
    void check(int fail,const RowSet& rev,const List& k,U starts,vector<Edge>& other){
        if(fail==-2){
            bool impossible=false;
            for(auto& w:wires)impossible|=w[f]==(f==1?deck[0]:w[2]);
            assert(impossible);return;
        }
        U available=0;
        for(int r=0;r<=m;r++)if(all_of(reset.begin(),reset.end(),[&](int y){return (rev[y]>>r)&1;}))
            available|=1u<<r;
        assert(available==starts);
        if(fail==-1){assert(!available);return;}
        if(fail>=0){assert(!residue(rev,k,groups[fail]));return;}
        for(auto p=groups.rbegin();p!=groups.rend();p++){
            auto& obs=p->front();
            U mask=residue(rev,k,*p);
            assert(mask);
            other.push_back({obs.g,M+obs.h,mask});
        }
    }
    void replay(const List& cols,const List& k,int start,const Domains& answer){
        int p=-1;
        for(auto& w:wires){
            p++;
            int g=f==1?deck[0]:w[2],h=-1;
            for(int i=f;i<int(w.size());i++){
                if(omitted[i-f]){h=g;g=w[i];continue;}
                int r=i==f?start:(low(answer[g])-low(answer[M+h])+m+k[i-f]+second[p])%m;
                int hits=0;
                for(int x:cols)hits+=physical[g][Q[r][x]]==w[i];
                assert(hits==1);
                h=g;g=w[i];
            }
        }
    }
};
struct Tally{
    long long nodes=0,replayed=0;
    int count=0,local=0,first=0,barred=0,proof=0,yes=0,unknown=0,branch=0;
    double a=0,b=0;
};
void trial(Cell& c,const List& cols,const List& k,const List& k2,
           const Cell::RowSet& direct,const Cell::RowSet& rev,Tally& stats,int id,double limit){
    vector<Edge> edges,other;
    edges.reserve(c.groups.size());
    U starts=0;
    int fail=c.intersect(direct,k,edges,starts);
    c.check(fail,rev,k2,starts,other);
    stats.count++;
    if(fail!=-3){
        if(fail>=0&&id<0){
            auto& o=c.groups[fail].front();
            printf("pair %d %d\n",o.g,o.h);
        }
        if(fail==-2)stats.barred++;
        else if(fail==-1)stats.first++;
        else stats.local++;
        return;
    }
    for(int i=0;i<int(edges.size());i++)assert(edges[i].mask==other[edges.size()-1-i].mask);
    double t=now(),mid=t;
    Search s{};s.m=c.m;s.n=M*2;s.budget.end=t+limit;
    Replay check(s.proof);
    int status=-1;
    try{
        s.setup(edges);
#ifdef ANCHOR
        s.select_anchor();
#endif
        Domains vals;vals.fill(c.full);
        bool sat=s.visit(vals);
        mid=now();
        if(mid>t+limit)throw Cap{};
        check.m=c.m;check.n=M*2;check.budget.end=mid+limit;
        if(!sat){
            check.init(other,s.roots);
            Domains vals;vals.fill(c.full);
            for(int root:s.roots)vals[root]=1;
            check.read(vals);
            assert(check.cursor==s.proof.size()&&s.budget.nodes==check.budget.nodes);
        }else c.replay(cols,k2,low(starts),s.answer);
        if(now()<=mid+limit)status=sat;
    }catch(Cap&){if(!check.budget.end)mid=now();}
    double end=now();
    stats.a+=mid-t;stats.b+=end-mid;
    stats.nodes+=s.budget.nodes;
    stats.replayed+=check.budget.nodes;
    if(!status){
        stats.proof++;
        stats.branch+=s.budget.nodes>1;
    }else{
        if(status>0)stats.yes++;else stats.unknown++;
        printf("case %d %d %lld %lld\n",id,status,s.budget.nodes,check.budget.nodes);
    }
}
#ifndef SUBROUTINE
int main(){
    int mode,m,f,n;
    double cap,limit;
    map<int,Matrix> catalogue;
    while(scanf("%d%d%d%d%lf%lf",&mode,&m,&f,&n,&cap,&limit)==6){
        if(mode==0){
            Matrix cols(n,List(m));
            for(auto& row:cols)for(int& x:row){int ok=scanf("%d",&x);assert(ok==1&&x>=0&&x<82);}
            catalogue[m]=cols;
            continue;
        }
        double t=now();
        Cell c;c.read(m,f);
        if(mode==5){
            int count;int ok=scanf("%d",&count);assert(ok==1);
            while(count--){
                int t;ok=scanf("%d",&t);assert(ok==1&&t>=1&&t<160);
                c.omitted[t]=true;
            }
            for(auto& g:c.groups)g.erase(remove_if(g.begin(),g.end(),[&](Observation o){return c.omitted[o.t];}),g.end());
            c.groups.erase(remove_if(c.groups.begin(),c.groups.end(),[](auto& g){return g.empty();}),c.groups.end());
        }
        int special=0;
        if(mode==7){int ok=scanf("%d",&special);assert(ok==1);}
        Tally stats;
        List k(160),k2(160);
        Cell::RowSet x,y;
        const auto& cat=catalogue.at(m);
        if(mode==1)c.digits(1,0,k,k2);
        else c.tables(cat[n],x,y);
        int requested=mode==1?int(cat.size()):m*m;
        if(mode>=3)requested=1;
        if(mode==6)requested=1+255*(m-1);
        for(int i=0;i<requested;i++){
            if((i%8)==0&&now()-t-min(stats.a,stats.b)>=cap)break;
            if(mode==6||mode==7)c.phase(mode==6?i:special);
            if(mode==1)c.tables(cat[i],x,y);
            else c.digits(mode>=3?1:i/m,mode>=3?0:i%m,k,k2);
            trial(c,cat[mode==1?i:n],k,k2,x,y,stats,mode==4?-1:i,limit);
        }
        printf("sum %d %d %d %d %d %d %d %d %d %lld %lld %.7f %.7f %.7f\n",
            requested,stats.count,stats.barred,stats.first,stats.local,stats.proof,stats.branch,
            stats.yes,stats.unknown,stats.nodes,stats.replayed,stats.a,stats.b,now()-t);
        fflush(stdout);
    }
}
#endif
