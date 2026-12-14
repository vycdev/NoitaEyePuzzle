#include "domain.hpp"
struct Cuts{
    int left=4096;
    double deadline;
    vector<pair<int,int>> proof;
    bool reject(Bound& s){
        if(!s.prune()){
            proof.push_back({0,0});return true;
        }
        if(!left || cpu()>=deadline) return false;
        int choice=0,cut=0,score=0;
        // Split a parent on a change of the reader at the request.
        // Favour a change at an actual fork, then large two-sided cuts.
        for(int v:s.q.edges){
            int p=s.q.parent[v];
            auto& intervals=s.times[p];
            int a=intervals.front().first,b=intervals.back().second;
            if(a==b) continue;
            int k=a+(b-a)/2;
            int r=s.q.a.rank(s.q.x[v],a);
            int w=1;
            for(auto [l,h]:intervals){
                while(l<=h && s.q.a.rank(s.q.x[v],l)==r) l++;
                if(l<=h){
                    w+=100; k=l-1;break;
                }
            }
            if(s.q.tree.nodes[p].children.size()>1) w+=30;
            w+=min(20,min(b-k,k-a+1));
            if(w>score){choice=p;cut=k;score=w;}
            if(score>145) break;
        }
        if(!choice) return false;
        proof.emplace_back(choice,cut);
        left--;
        Runs low,high;
        for(auto [a,b]:s.times[choice]){
            add(low,a,min(b,cut));add(high,max(a,cut+1),b);
        }
        assert(!low.empty() && !high.empty());
        Bound other=s;
        s.times[choice].swap(low);
        if(!reject(s)) return false;
        other.times[choice].swap(high);
        return reject(other);
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    ifstream in("generated/work_W724/hitting.log");
    int id,l,h,cost,bound,terminal,len,n=0;
    while(in>>id>>l>>h>>cost>>bound>>terminal>>len){
        vector<Wide> groups;
        for(int i=0;i<len;i++){
            Word x,y;in>>x>>y;
            groups.push_back((Wide(y)<<64)|x);
        }
        if(!terminal || bound==3) continue;
        auto& b=list.at(id);
        auto& o=b.dr==1?fw:bw;
        auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
        auto packet=requests(rec,b.id,rec.lines);
        Problem q(o,packet,bank);
        Wide active=0;
        for(int i=0;i<37;i++) active|=Wide(1)<<(1+(b.lo-1+i*b.step)%82);
        int spent=0;
        assert(l==h && bound==2);
        for(int r=1;r<=82;r++) if(active>>r&1) for(int j=r+1;j<=82;j++) if(active>>j&1){
            Wide omit=(Wide(1)<<r)|(Wide(1)<<j);
            if(any_of(groups.begin(),groups.end(),[&](Wide x){return !(omit&x);})) continue;
            Bound state(q,l,h);
            state.active=active^omit;
            Cuts cuts{min(4096,95000-spent),deadline,{}};
            int before=cuts.left;
            bool failed=cuts.reject(state);
            int used=before-cuts.left;
            spent+=used;
            cout<<id<<' '<<l<<' '<<r<<' '<<j<<' '<<failed<<' '<<used<<' '<<cpu();
            if(failed) for(auto [v,t]:cuts.proof) cout<<' '<<v<<' '<<t;
            cout<<endl;
            n++;
        }
    }
    cout<<"cpu "<<cpu()<<" cases "<<n<<endl;
}
