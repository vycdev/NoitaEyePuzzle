#include "phase.hpp"
using Packet=array<Wire,9>;
struct Node {
    Wire ask;
    vector<int> children;
};
struct Tree {
    vector<Node> nodes;
    explicit Tree(const Packet& packet,bool clock){
        nodes.emplace_back();
        for(auto& line:packet){
            int p=0;
            for(int x:line){
                int branch=-1;
                for(int q:nodes[p].children) if(clock || nodes[q].ask[0]==x){
                    branch=q;break;
                }
                if(branch<0){
                    branch=nodes.size();
                    nodes[p].children.push_back(branch);
                    nodes.push_back(Node{{x},{}});
                }else if(clock){
                    auto& tests=nodes[branch].ask;
                    if(find(tests.begin(),tests.end(),x)==tests.end()) tests.push_back(x);
                }
                p=branch;
            }
        }
    }
    Mask evaluate(const Blocks& b,int p=0)const{
        auto& current=nodes[p];
        Mask m;
        for(int q:current.children){
            auto child=evaluate(b,q);
            if(child.empty()) return {};
            if(m.empty()) m=std::move(child);
            else{
                Word any=0;
                for(int i=0;i<words;i++){
                    m[i]&=child[i];
                    any|=m[i];
                }
                if(!any) return {};
            }
        }
        if(!p) return m;
        if(m.empty()) m=b[current.ask[0]];
        else if(!reduce(m,b[current.ask[0]])) return {};
        for(int k=1;k<int(current.ask.size());k++){
            Word any=0;
            auto& g=b[current.ask[k]];
            for(int i=0;i<words;i++){
                m[i]&=g[i];
                any|=m[i];
            }
            if(!any) return {};
        }
        return m;
    }
};
using Cycles=vector<Wide>;

// Independent recurrence using lexicographically sorted sequences. At each
// depth merge the future sets of all panels with equal prefixes *before*
// asking which earlier times can lead to this intersection.
Cycles verify(const Replay& tbl,const Packet& sorted,bool clock,int k=0,int lo=0,int hi=9){
    Cycles m;
    for(int i=lo;i<hi;){
        if(int(sorted[i].size())<=k){i++;continue;}
        int j=i+1;
        if(clock) j=hi;
        else while(j<hi && int(sorted[j].size())>k && sorted[j][k]==sorted[i][k]) j++;
        auto child=verify(tbl,sorted,clock,k+1,i,j);
        if(child.empty()) return {};
        if(m.empty()) m=std::move(child);
        else{
            Wide any=0;
            for(int t=0;t<turns;t++){
                m[t]&=child[t];
                any|=m[t];
            }
            if(!any) return {};
        }
        i=j;
    }
    if(!k) return m;
    if(m.empty()) m.assign(turns,full);
    Wide zero=m[0];
    for(int t=0;t<turns;t++){
        Wide u=m[t],v=t+1==turns?zero:m[t+1];
        Wide out=0;
        if(u){
            int n=(u>>64)?128-__builtin_clzll(Word(u>>64)):64-__builtin_clzll(Word(u));
            out=(Wide(1)<<n)-1;
        }
        if(v) out|=full^((v&-v)-1);
        m[t]=out;
    }
    array<bool,83> used{};
    for(int i=lo;i<hi;i++) if(int(sorted[i].size())>=k){
        int x=sorted[i][k-1];
        if(used[x]) continue;
        used[x]=true;
        Wide any=0;
        for(int t=0;t<turns;t++){
            m[t]&=tbl.allowed[x];
            any|=m[t];
            x=tbl.loc[x][82];
        }
        if(!any) return {};
    }
    return m;
}

Count checked(const Tree& tree,const Blocks& b,const Replay& replay,const Packet& sorted,bool clock){
    auto primary=tree.evaluate(b);
    auto check=verify(replay,sorted,clock);
    Count count=0;
    for(int q=0;q<turns;q++){
        Wide v=0;
        if(!primary.empty()){
            int j=q*82/64,s=q*82%64;
            v=(Wide(primary[j+1])<<64)|primary[j];
            v>>=s;
            if(s>46) v|=Wide(primary[j+2])<<(128-s);
        }
        assert((v&full)==(check.empty()?0:check[q]));
        count+=__builtin_popcountll(Word(v))+__builtin_popcountll(Word((v&full)>>64));
    }
    return count;
}

struct Frame {
    Packet packet;
    Tree trie,common;
    explicit Frame(const Packet& p):packet(p),trie(p,false),common(p,true){
        sort(packet.begin(),packet.end());
    }
};
Count independent(const Packet& p,const Blocks& b){
    Mask common(words,ones);
    common.back()=endmask;
    for(int i:{4,2,7,5,3,6,8,1,0}){
        auto m=feasible(b,p[i]);
        Word any=0;
        for(int j=0;j<words;j++){
            common[j]&=m[j];
            any|=common[j];
        }
        if(!any) return 0;
    }
    Count total=0;
    for(Word v:common) total+=__builtin_popcountll(v);
    return total;
}
struct Summary {
    int tests=0;
    Count blocks[3]{},phases[3]{};
};
int main(int argc,char** argv){
    assert(argc==2);
    int dr=stoi(argv[1]);
    Record rec;
    auto start=chrono::steady_clock::now();
    Phase phase(rec,dr);
    int cases;
    cin>>cases;
    for(int i=0;i<cases;i++){
        int lo,stride,width,f,h,n,clock;
        cin>>lo>>stride>>width>>f>>h>>n>>clock;
        Packet packet;
        for(auto& a:packet){
            Wire w(n);
            for(int& c:w) cin>>c;
            a=coordinates(rec,w,f,h,false);
        }
        Frame plant(packet);
        auto b=phase.membership(lo,width,stride);
        Replay replay(rec,dr,lo,width,stride);
        for(bool same:{false,true}){
            const auto& tree=same?plant.common:plant.trie;
            auto m=tree.evaluate(b);
            assert(!m.empty() && (m[clock/64]>>(clock%64))&1);
            assert(checked(tree,b,replay,plant.packet,same));
        }
    }
    cout<<"controls "<<cases<<endl;
    array<Packet,4> packets;
    vector<Frame> frames;
    for(int id=0;id<4;id++){
        for(int m=0;m<9;m++) packets[id][m]=coordinates(rec,rec.lines[m],1+2*(id/2),id%2,false);
        frames.emplace_back(packets[id]);
    }
    Summary totals[4][38];
    for(int step=1;step<=40;step++){
        int expect[4];
        for(auto& v:expect){cin>>v;assert(cin);}
        int before[4];
        for(int i=0;i<4;i++) before[i]=totals[i][37].blocks[0];
        for(int lo=1;lo<=82;lo++){
            bool active[4];
            for(int i=0;i<4;i++) active[i]=expect[i]>0;
            for(int w=37;w>=27;w--){
                if(none_of(active,active+4,[](bool x){return x;})) break;
                auto b=phase.membership(lo,w,step);
                Replay other(rec,dr,lo,w,step);
                for(int i=0;i<4;i++) if(active[i]){
                    auto& s=totals[i][w];
                    s.tests++;
                    Count n=independent(packets[i],b);
                    if(!n){active[i]=false;continue;}
                    auto& a=frames[i];
                    Count shared=checked(a.trie,b,other,a.packet,false);
                    Count clock=checked(a.common,b,other,a.packet,true);
                    assert(n>=shared && shared>=clock);
                    int j=0;
                    for(auto v:{n,shared,clock}){
                        s.blocks[j]+=bool(v);
                        s.phases[j]+=v;
                        j++;
                    }
                }
            }
        }
        for(int i=0;i<4;i++) assert(totals[i][37].blocks[0]==Count(before[i]+expect[i]));
        if(step%5==0) cerr<<"history "<<dr<<' '<<step<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
    for(int id=0;id<4;id++) for(int w=37;w>=27;w--){
        auto& s=totals[id][w];
        cout<<"width "<<1+2*(id/2)<<' '<<id%2<<' '<<w<<' '<<s.tests;
        for(int i=0;i<3;i++) cout<<' '<<s.blocks[i]<<' '<<s.phases[i];
        cout<<"\n";
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
