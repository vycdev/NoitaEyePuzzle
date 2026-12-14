#include "search.hpp"
#include <set>
struct Cover {
    int m,n;
    Mask labels[128],covers[83],all;
    long long dfs,flat;
    set<Mask> direct,branch;
    void enumerate(int size,Mask selected,Mask todo,int start){
        if(!size){
            if(!todo)direct.insert(selected);
            if(++flat>5000000)throw Cap();
            return;
        }
        for(int x=start;x<=n-size;x++)enumerate(size-1,selected|bit(x),todo&~covers[x],x+1);
    }
    void visit(Mask T,Mask todo,Mask possible,int left){
        if(++dfs>5000000)throw Cap();
        if(!left){
            if(!todo)branch.insert(T);
            return;
        }
        Mask cand=possible;
        for(Mask z=todo;z;z&=z-1){
            auto a=labels[first(z)]&possible;
            if(countbits(a)<countbits(cand))cand=a;
        }
        for(;cand;cand&=cand-1){
            int x=first(cand);
            possible^=bit(x);
            visit(T|bit(x),todo&~covers[x],possible,left-1);
        }
    }
    void run(){
        while(cin>>n>>m){
            assert(n<=83 && m<128);
            fill(covers,covers+83,0);
            for(int i=0;i<m;i++){
                labels[i]=0;int k;cin>>k;
                for(int j=0;j<k;j++){
                    int x;cin>>x;
                    labels[i]|=bit(x);covers[x]|=bit(i);
                }
            }
            direct.clear();branch.clear();dfs=flat=0;
            all=bit(m)-1;
            for(int i=2;i<=4;i++){
                enumerate(i,0,all,0);visit(0,all,bit(n)-1,i);
            }
            assert(direct==branch);
            cout<<flat<<" "<<dfs<<" "<<direct.size()<<"\n";
            for(Mask bits:direct){
                cout<<countbits(bits);
                for(;bits;bits&=bits-1)cout<<" "<<first(bits);
                cout<<"\n";
            }
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);Cover c;c.run();
}
