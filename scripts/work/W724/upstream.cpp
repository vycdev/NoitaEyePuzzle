#include "physical.hpp"
using namespace physical;
using Key=array<int,4>;
using Map=map<Key,List>;
Map stored(string name){
    ifstream f("generated/work_W724/"+name);
    if(name=="phases"){int n;f>>n;assert(n==198);}
    Map all;
    int dr,step,lo,i,n;
    while(f>>dr>>step>>lo>>i>>n){
        auto& row=all[{dr,step,lo,i}];
        assert(row.empty());
        row.resize(n);
        for(int& t:row) f>>t;
        assert(f);
    }
    return all;
}
using SlotMasks=array<Cycle,83>;
// Cursor residues that can lead to any bit within 82 steps.
void predecessors(Cycle& v){
    U firstWord=v.front();
    for(int i=0;i<turns;i++){
        U a=v[i],b=i+1<turns?v[i+1]:firstWord;
        U start=a?(U(2)<<last(a))-1:0;
        U end=b?fill82&~((b&-b)-1):0;
        v[i]=start|end;
    }
}
bool intersect(Cycle& u,const Cycle& v){
    U any=0;
    for(int j=0;j<turns;j++) any|=(u[j]&=v[j]);
    return any;
}
List points(const Cycle& m){
    List out;
    for(int q=0;q<turns;q++) for(U x=m[q];x;x&=x-1)
        out.push_back(82*q+first(x));
    return out;
}
List independent(const Rows& seq,const SlotMasks& allowed){
    Cycle roots(turns,fill82);
    for(int j:{2,4,7,5,3,6,8,1,0}){
        auto& row=seq[j];
        Cycle times=allowed[row.back()];
        for(int k=int(row.size())-2;k>=0;k--){
            predecessors(times);
            if(!intersect(times,allowed[row[k]])) return {};
        }
        if(!intersect(roots,times)) return {};
    }
    return points(roots);
}
bool indexClock(const Rows& seq,const SlotMasks& allowed){
    size_t maxLen=0;
    for(auto& row:seq) maxLen=max(maxLen,row.size());
    Cycle valid(turns,fill82);
    for(int k=int(maxLen)-1;k>=0;k--){
        predecessors(valid);
        for(auto& row:seq) if(k<int(row.size()) && !intersect(valid,allowed[row[k]])) return false;
    }
    return true;
}
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto independentRows=stored("independent.log"),sharedRows=stored("phases");
    assert(sharedRows.size()==198 && independentRows.size()==1192);
    array<Rows,4> req;
    for(int i=0;i<4;i++) for(auto& line:wires){
        auto d=fw.start(i,line);
        List v;
        for(int j=1+2*(i/2);j<int(line.size());j++){
            int r=where(d,line[j]);
            assert(r);
            v.push_back(r);swap(d[0],d[r]);
        }
        req[i].push_back(v);
    }
    int cells=0,isolated=0,trie=0,ind=0,shared=0;
    for(int dr:{1,-1}){
        const auto& m=dr==1?fw:bw;
        SlotMasks mask;
        for(int step=1;step<=40;step++){
            for(int lo=1;lo<=82;lo++){
                if(seconds()>deadline) return 2;
                auto bank=Setting{dr,step,lo,0,{}}.bank();
                U within[83]{};
                for(int r=1;r<=82;r++) for(int j=0;j<82;j++)
                    if(bank[m.image[0][j][r]]) within[r]|=U(1)<<j;
                for(int r=1;r<=82;r++){
                    mask[r].resize(turns);
                    for(int j=0;j<turns;j++) mask[r][j]=within[m.warm[j*82][r]];
                }
                for(int i=0;i<4;i++){
                    Key key={dr,step,lo,i};
                    cells++;
                    List start=independent(req[i],mask);
                    if(start.empty()){
                        assert(!independentRows.count(key) && !sharedRows.count(key));
                        continue;
                    }
                    assert(independentRows.at(key)==start);
                    isolated++;
                    ind+=start.size();
                    Tree tree(m,i,wires);
                    tree.back(bank);
                    List common=tree.roots();
                    if(common.empty()){assert(!sharedRows.count(key));continue;}
                    assert(sharedRows.at(key)==common);
                    assert(!indexClock(req[i],mask));
                    trie++;
                    shared+=common.size();
                }
            }
            if(step%5==0) cout<<dr<<' '<<step<<' '<<isolated<<' '<<trie<<' '<<seconds()<<endl;
        }
    }
    assert(cells==26240 && isolated==1192 && trie==198 && ind==2943537 && shared==95382);
    cout<<"cpu "<<seconds()<<" cells "<<cells<<" independent "<<isolated<<' '<<ind<<" shared "<<trie<<' '<<shared<<" clock 0"<<endl;
}
