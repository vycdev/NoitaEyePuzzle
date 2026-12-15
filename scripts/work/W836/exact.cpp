// Use the same inner decisions with the entire sorted tail supplied.
#include "common.h"
#if ASCENDING
#include "inner-records.h"
using Inner=Records;
#else
#include "inner-boolean.h"
using Inner=Boolean;
#endif
vector<Mask> sets;
uint64_t outer,inner;
bool checkOrder(Input& d,int k,Mask front){
    d.check();
    sets.push_back(front);
    Input sub=d;
    int u=k;
    assert(sub.fixed.empty());
    for(int x=0;x<d.A;x++)if(!(front&bit(x)))sub.fixed.emplace_back(x,u++);
    assert(u==d.A);
    Inner solver(sub);
    bool yes=false;
    try{
        yes=solver.solve();
    }catch(Timeout&){
        inner+=sub.branches-d.branches;
        d.branches=sub.branches;
        throw;
    }
    inner+=sub.branches-d.branches;
    d.branches=sub.branches;
    if(yes){
        d.result=sub.result;
        d.row=sub.row;
        for(auto [x,v]:sub.fixed)assert(d.result[x]==v);
    }
    return yes;
}
#include "sets.h"
#if ASCENDING
using SetTest=Ascending;
#else
using SetTest=Descending;
#endif
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int k,used;
    while(cin>>k>>used){
        Input d;
        if(!d.read())return 2;
        assert(0<=used && used<=5000000 && 0<=k && k<=d.A);
        d.branches=used;
        inner=0;sets.clear();
        string status;
        try{
            d.check();
            SetTest probe(d,k);
            status=probe.solve()?"YES":"NO";
            d.check();
        }catch(Timeout&){status="CAP";}
        sort(sets.begin(),sets.end());
        assert(adjacent_find(sets.begin(),sets.end())==sets.end());
        outer=d.branches-used-inner;
        cout<<d.tag<<' '<<status<<' '<<cpu()-d.begin<<' '<<outer<<' '<<inner<<' '<<sets.size();
        for(Mask s:sets)cout<<' '<<s;
        if(status=="YES"){
            cout<<' '<<d.row;
            for(int v:d.result)cout<<' '<<v;
        }
        cout<<"\n";
    }
}
