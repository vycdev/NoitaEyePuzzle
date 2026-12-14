// W760 controls. C1: W745's tiny grid, exhaustive over all 4,096 pair
// functions, with copy constraints. C2: full-size nine-panel copy plants.
#include "forward760.hpp"
#include "physical760.hpp"
#include "copies.hpp"
#include <cstring>
using namespace joint760;
bool COPYFIRST=false;

int nodeAt(const Problem& q,const Packet& pkt,int j,int depth){
    int v=0;
    for(int d=0;d<=depth;d++){
        int next=-1;
        for(int c:q.tree.nodes[v].children) if(q.x[c]==pkt[j][d]){assert(next<0);next=c;}
        assert(next>0);
        v=next;
    }
    return v;
}

void tiny(){
    // Copy sets over visits of two lines of four visits (visit 3 is terminal).
    vector<vector<int>> sets={{2},{1,2},{0,1,2},{0,2}};
    long long cases=0,feasiblePlain=0,feasibleCopy=0,rejectedDirect=0,splits=0,nodeSplits=0,
              negSplits=0,glyphEqualCopyInfeasible=0,trivialSame=0,checkedNeg=0;
    for(auto& S:sets){
        int smask=0;for(int i:S)smask|=1<<i;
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
                static bool plain[81][81],copy[81][81];
                memset(plain,0,sizeof plain);memset(copy,0,sizeof copy);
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
                    for(int u=0;u<16;u++) for(int v=0;v<16;v++){
                        plain[seen[u]][seen[v]]=true;
                        if(((u^v)&smask)==0) copy[seen[u]][seen[v]]=true;
                    }
                }
                for(int i=0;i<81;i++) for(int j=0;j<81;j++){
                    Packet packet;
                    for(int x=0;x<2;x++) for(int n:{27,9,3,1}) packet[x].push_back(1+(x?j:i)/n%3);
                    Problem q(orbit,packet,b);
                    cases++;
                    bool ok=copy[i][j];
                    feasiblePlain+=plain[i][j];feasibleCopy+=ok;
                    assert(!ok || plain[i][j]);
                    Wire cn;
                    bool glyphEqual=true;
                    for(int s:S){
                        int a=nodeAt(q,packet,0,s),c=nodeAt(q,packet,1,s);
                        glyphEqual&=packet[0][s]==packet[1][s];
                        if(a==c){trivialSame++;continue;}
                        cn.push_back(a);cn.push_back(c);
                    }
                    if(plain[i][j] && !ok && glyphEqual) glyphEqualCopyInfeasible++;
                    if(!member(q.good[0],t)){assert(!ok);continue;}
                    Solver a(q,t,t,1e9,200000,cn);a.copyFirst=COPYFIRST;
                    if(!a.propagate()){assert(!ok);rejectedDirect++;continue;}
                    Result res=a.run(true);
                    splits+=a.splits;nodeSplits+=a.nodeSplits;
                    assert(res==(ok?exists:impossible));
                    if(!ok){negSplits+=a.splits;checkedNeg++;continue;}
                    Wire used(pairs,-1),reader(q.N,0);
                    for(int v=1;v<q.N;v++){
                        int p=q.parent[v],r=orbit.rank(q.x[v],a.path[p]);
                        assert(r>0 && r<3);
                        reader[v]=r;
                        if(q.good[v].empty()) continue;
                        int pr=p?orbit.rank(q.x[p],a.path[q.parent[p]]):0;
                        int k=pr*B+r,d=a.path[v]-a.path[p];
                        assert(0<=d && d<=3 && (used[k]<0 || used[k]==d));
                        used[k]=d;
                    }
                    for(int c=0;c<int(cn.size());c+=2) assert(reader[cn[c]]==reader[cn[c+1]]);
                }
            }
        }
    }
    cout<<"tiny cases plain_feasible copy_feasible direct_no splits node_splits negative_splits negatives_branched glyph_equal_copy_infeasible trivial_same cpu\n";
    cout<<"tiny "<<cases<<' '<<feasiblePlain<<' '<<feasibleCopy<<' '<<rejectedDirect<<' '<<splits<<' '<<nodeSplits<<' '
        <<negSplits<<' '<<checkedNeg<<' '<<glyphEqualCopyInfeasible<<' '<<trivialSame<<' '<<cpu()<<endl;
}

void controls(){
    Record rec;
    int n;cin>>n;assert(n==8);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine plus(1),minus(-1);
    cout<<"plant i dr id delayed copies supplied_ok copy_glyph_equal short_status short_splits short_nodesplits full_status full_splits cpu"<<endl;
    int shortPass=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,t,L,delayed;cin>>dr>>id>>step>>lo>>t>>L>>delayed;
        Wire c(pairs);for(int& x:c) cin>>x;
        int f=1+2*(id/2);
        vector<Wire> lines(9,Wire(L+f));
        for(auto& line:lines)for(int& x:line)cin>>x;
        assert(cin);
        auto where=w760::places(w760::runs(2),f,delayed);
        auto pkt=requests(rec,id,lines);
        auto b=(dr==1?pos:neg).membership(lo,37,step);
        auto bank=physical::Setting{dr,step,lo,id,{}}.bank();
        auto& m=dr==1?plus:minus;
        auto& orbit=dr==1?fw:bw;
        Problem q(orbit,pkt,b);
        assert(member(q.good[0],t));
        Wire cn;
        int glyphEqual=0;
        for(auto [j,d]:where) cn.push_back(nodeAt(q,pkt,j,d));
        for(int k=0;k<int(where.size());k+=2) glyphEqual+=lines[where[k].first][where[k].second+f]==lines[where[k+1].first][where[k+1].second+f];
        // Supplied path must survive the copy-constrained propagation.
        Solver a(q,t,t,cpu()+30,200000,cn);a.copyFirst=COPYFIRST;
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
        for(int k=0;k<int(cn.size());k+=2) assert(rank[cn[k]]==rank[cn[k+1]]);
        auto z=forward(q,path,m,id,lines,bank);
        for(int k=0;k<int(where.size());k+=2)
            assert(z.positions[where[k].first][where[k].second]==z.positions[where[k+1].first][where[k+1].second]);
        // Short versions through raw index 52 (every copy run nonterminal).
        auto shortLines=lines;
        for(auto& line:shortLines) line.resize(53);
        auto spkt=requests(rec,id,shortLines);
        Problem sq(orbit,spkt,b);
        Wire scn;
        for(auto [j,d]:where) scn.push_back(nodeAt(sq,spkt,j,d));
        Solver s(sq,t,t,cpu()+120,200000,scn);s.copyFirst=COPYFIRST;
        Result sr=s.run(true);
        if(sr==exists){
            auto zz=forward(sq,s.path,m,id,shortLines,bank);
            for(int k=0;k<int(where.size());k+=2)
                assert(zz.positions[where[k].first][where[k].second]==zz.positions[where[k+1].first][where[k+1].second]);
            shortPass++;
        }
        // Full length unsupplied attempt, counted separately.
        Result fr=a.run(true);
        assert(fr!=impossible);
        if(fr==exists){
            auto zz=forward(q,a.path,m,id,lines,bank);
            for(int k=0;k<int(where.size());k+=2)
                assert(zz.positions[where[k].first][where[k].second]==zz.positions[where[k+1].first][where[k+1].second]);
        }
        cout<<"plant "<<i<<' '<<dr<<' '<<id<<' '<<delayed<<' '<<cn.size()/2<<' '<<1<<' '<<glyphEqual<<' '
            <<sr<<' '<<s.splits<<' '<<s.nodeSplits<<' '<<fr<<' '<<a.splits<<' '<<cpu()<<endl;
    }
    cout<<"short_pass "<<shortPass<<endl;
}
int main(int argc,char** argv){
    string mode=argc>1?argv[1]:"all";
    COPYFIRST=argc>2 && string(argv[2])=="copyfirst";
    if(mode=="tiny"||mode=="all") tiny();
    if(mode=="plants"||mode=="all") controls();
}
