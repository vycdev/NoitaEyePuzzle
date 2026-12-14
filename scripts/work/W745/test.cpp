#include "forward.hpp"
using namespace joint;
bool enhanced=false;
void tiny(){
    long long cases=0,passed=0,yes=0,rejected=0,cuts=0,unsatCuts=0,wraps=0,orders=0;
    for(int dr:{1,-1}){
        vector<Interval> tape={{3,1},{2,1},{1,0}};
        if(dr<0) reverse(tape.begin(),tape.end());
        Orbit orbit(tape,9);
        Blocks b;
        for(int i=0;i<4;i++){
            b[i].assign(1,0);
            for(int t=0;t<orbit.P;t++)
                if(orbit.rank(i,t)>0 && orbit.rank(i,t)<3) b[i][0]|=Word(1)<<t;
        }
        auto move=[&](Wire& d,int k){auto [u,v]=tape[k%3]; if(v) swap(d[u],d[v]);};
        for(int t=0;t<9;t++){
            bool oracle[81][81]{};
            // W724 memorytest grid. Encrypt physically, recording every
            // two-panel result possible for the same legal total function.
            for(int key=0;key<4096;key++){
                int seen[16];
                for(int line=0;line<16;line++){
                    Wire d={0,1,2,3},unmoved=d;
                    int at=0,prev=0,z=0;
                    while(at<t) move(d,at++);
                    for(int i=0;i<4;i++){
                        int r=1+((line>>i)&1);
                        int y=find(unmoved.begin(),unmoved.end(),d[r])-unmoved.begin();
                        assert(y>=1 && y<=3);
                        z=z*3+y-1;
                        swap(d[r],d[0]);swap(unmoved[0],unmoved[y]);
                        int k=(key>>(2*(prev*2+r-1)))&3;
                        if(i<3) for(int j=0;j<k;j++) move(d,at++);
                        prev=r;
                    }
                    seen[line]=z;
                }
                for(int u:seen) for(int v:seen) oracle[u][v]=true;
            }
            for(int i=0;i<81;i++) for(int j=0;j<81;j++){
                Packet packet;
                for(int x=0;x<2;x++) for(int n:{27,9,3,1}) packet[x].push_back(1+(x?j:i)/n%3);
                Problem q(orbit,packet,b);
                cases++;
                bool ok=oracle[i][j];yes+=ok;
                if(!member(q.good[0],t)){assert(!ok);continue;}
                passed++;
                Solver a(q,t,t,1000);
                if(!a.propagate()){assert(!ok);rejected++; continue;}
                Result res=a.run(enhanced);
                cuts+=a.splits;
                assert(res==(ok?exists:impossible));
                if(!ok){unsatCuts+=a.splits;continue;}
                Wire used(pairs,-1);
                for(int v=1;v<q.N;v++){
                    int p=q.parent[v],r=orbit.rank(q.x[v],a.path[p]);
                    assert(r>0 && r<3);
                    if(q.good[v].empty()) continue;
                    int pr=p?orbit.rank(q.x[p],a.path[q.parent[p]]):0;
                    int k=pr*B+r,d=a.path[v]-a.path[p];
                    assert(0<=d && d<=3 && (used[k]<0 || used[k]==d));
                    used[k]=d;
                    wraps+=a.path[p]/9!=a.path[v]/9;
                    orders+=pr>0 && used[r*B+pr]>=0 && used[r*B+pr]!=d;
                }
            }
        }
    }
    assert(cases==118098 && passed==45072 && yes==43572 && wraps && orders);
    cout<<"tiny cases shared feasible direct_no splits negative_splits wraps asymmetric cpu\n";
    cout<<"tiny "<<cases<<' '<<passed<<' '<<yes<<' '<<rejected<<' '<<cuts<<' '<<unsatCuts<<' '<<wraps<<' '<<orders<<' '<<cpu()<<endl;
}
void controls(){
    Record rec;
    int n;cin>>n;assert(n==16);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine plus(1),minus(-1);
    cout<<"plant id direction frame_id events zero full wraps one_rejected short_splits full_status full_splits restarts cpu"<<endl;
    int reject=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,t,L;cin>>dr>>id>>step>>lo>>t>>L;
        Wire c(pairs);for(int& x:c) cin>>x;
        vector<Wire> lines(9,Wire(L+1+2*(id/2)));
        for(auto& line:lines)for(int& x:line)cin>>x;
        assert(cin);
        auto pkt=requests(rec,id,lines);
        auto b=(dr==1?pos:neg).membership(lo,37,step);
        auto bank=physical::Setting{dr,step,lo,id,{}}.bank();
        auto& m=dr==1?plus:minus;
        auto& orbit=dr==1?fw:bw;
        Problem q(orbit,pkt,b);
        assert(member(q.good[0],t));
        Solver a(q,t,t,min(300.,cpu()+(enhanced?30:8)),enhanced?200000:2048);
        assert(a.propagate());
        Wire path(q.N),rank(q.N);
        path[0]=t;
        for(int v:q.edges){
            int p=q.parent[v];
            int r=rank[v]=orbit.rank(q.x[v],path[p]);
            int k=rank[p]*B+r;
            path[v]=path[p]+c[k];
            assert(a.has(v,r,path[v]) && (a.domain[k]>>c[k]&1));
        }
        auto z=forward(q,path,m,id,lines,bank);
        assert(z.full && z.zero && z.wraps==9 && z.changed && z.cross);
        bool fails=!Bound(q,t,t).prune();
        reject+=fails;
        Result result=a.run(enhanced);
        assert(result!=impossible);
        if(result==exists) forward(q,a.path,m,id,lines,bank);
        for(auto& line:lines)line.resize(9+1+2*(id/2));
        Problem shortCase(orbit,requests(rec,id,lines),b);
        Solver s(shortCase,t,t,cpu()+5,20000);
        assert(s.run(enhanced)==exists);
        forward(shortCase,s.path,m,id,lines,bank);
        cout<<"plant "<<i<<' '<<dr<<' '<<id<<' '<<z.events<<' '<<z.zero<<' '<<z.full<<' '<<z.wraps<<' '<<fails<<' '<<s.splits<<' '<<result<<' '<<a.splits<<' '<<a.restarts<<' '<<cpu()<<endl;
    }
    assert(reject);
}
int main(int argc,char**){enhanced=argc>1;tiny();controls();}
