// Fixed graph only. No temporal search, no path closure inside the
// decision below. Share the deterministic construction of the core.
#include "graphs.hpp"
#include <random>
struct Absolute{
    struct Relation{int i,j;Wide d;};
    int n,m;
    vector<Relation> cells;
    int cuts=0,calls=0;
    Wide project(Wide a,Wide d,bool reverse)const{
        Wide ans=0;
        while(a){
            int x=lowbit(a);
            for(Wide k=d;k;k&=k-1){
                int y=(x+(reverse?lowbit(k):m-lowbit(k)))%m;
                ans|=Wide(1)<<y;
            }
            a&=a-1;
        }
        return ans;
    }
    int solve(vector<Wide> state){
        calls++;
        if(cpu()>19.9)return -1;
        bool change;
        do{
            change=false;
            for(auto [i,j,d]:cells){
                Wide r=state[j]&project(state[i],d,false);
                if(!r)return 0;
                Wide l=state[i]&project(r,d,true);
                if(!l)return 0;
                change|=l!=state[i] || r!=state[j];
                state[i]=l;state[j]=r;
            }
        }while(change);
        int smallest=m+1,at=-1;
        for(int i=0;i<n;i++){
            int b=bitcount(state[i]);
            if(b>1 && b<smallest){smallest=b;at=i;}
        }
        if(at<0){
            for(auto [i,j,d]:cells)
                assert(d>>((lowbit(state[i])+m-lowbit(state[j]))%m)&1);
            return 1;
        }
        if(cuts>=100000)return -1;
        cuts++;
        Wide d=state[at],a=0;
        for(int i=0;i<smallest/2;i++){a|=d&-d;d&=d-1;}
        state[at]=a;
        int r=solve(state);
        if(r)return r;
        state[at]=d;
        return solve(state);
    }
    int test(){
        Wire degree(n);
        for(auto c:cells){degree[c.i]++;degree[c.j]++;}
        vector<Wide> values(n,span(0,m-1));
        values[max_element(degree.begin(),degree.end())-degree.begin()]=1;
        return solve(values);
    }
};
int main(){
    mt19937 rng(752);
    int yes=0;
    for(int i=0;i<1000;i++){
        Absolute a{6,4,{}};
        for(int x=0;x<3;x++)for(int y=3;y<6;y++)a.cells.push_back({x,y,1+rng()%15});
        bool exists=false;
        for(int k=0;k<4096;k++){
            bool ok=true;
            for(auto [x,y,d]:a.cells)ok&=(d>>(((k>>(2*x))-(k>>(2*y)))&3))&1;
            exists|=ok;
        }
        assert(a.test()==int(exists));
        yes+=exists;
    }
    Record rec;
    auto b=loadBlocks()[24];
    physical::Machine m(b.dr);
    auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
    physical::Tree tr(m,b.id,rec.lines);
    tr.back(bank);
    audit752::Audit c(82,338790,338790,20);
    c.physicalTree(tr,338790,338790,bank);
    assert(c.stable() && rejects(c.counts));
    Graph d=c.counts;
    for(int k=0;k<pairs;k++)if(d[k]!=physical::fill83){
        d[k]=physical::fill83;
        if(!rejects(d))d[k]=c.counts[k];
    }
    map<int,int> idx;
    auto label=[&](int i){return idx.emplace(i,int(idx.size())).first->second;};
    Absolute a{15,83,{}};
    for(int k=0;k<pairs;k++)if(d[k]!=physical::fill83)
        a.cells.push_back({label(k/B),label(B+k%B),d[k]});
    assert(idx.size()==15 && a.cells.size()==22);
    auto cells=a.cells;
    int result=a.test(),base=a.cuts,passed=0,unknown=0;
    for(int i=0;i<22;i++){
        a.cells=cells;a.cells.erase(a.cells.begin()+i);
        int r=a.test();
        passed+=r==1;unknown+=r<0;
    }
    cout<<"tiny 1000 tiny_yes "<<yes<<" core_status "<<result<<" core_splits "<<base
        <<" deletions_yes "<<passed<<" deletions_unknown "<<unknown<<" all_splits "<<a.cuts
        <<" calls "<<a.calls<<" cpu "<<cpu()<<endl;
}
