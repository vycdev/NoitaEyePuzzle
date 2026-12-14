#include "search.hpp"
// Branch on one as-yet-unhit contradiction with fewest available cards.
struct Hit{
    int m;
    Mask labels[128],covers[83];
    long long nodes=0;
    bool possible(Mask todo,Mask options,int left){
        if(!todo)return true;
        if(!left)return false;
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
        Mask least=options;
        for(Mask z=todo;z;z&=z-1){
            Mask elig=options&labels[first(z)];
            if(!elig)return false;
            if(countbits(elig)<countbits(least))least=elig;
        }
        // Every solution hits this window. Do not retry an earlier choice
        // inside a later sibling.
        for(;least;least&=least-1){
            int x=first(least);
            options^=bit(x);
            if(possible(todo&~covers[x],options,left-1))return true;
        }
        return false;
    }
    void run(){
        while(cin>>m){
            Mask options=0;
            fill(covers,covers+83,0);
            for(int i=0;i<m;i++){
                labels[i]=0;int k;cin>>k;
                for(int j=0;j<k;j++){
                    int x;cin>>x;
                    labels[i]|=bit(x);
                    covers[x]|=bit(i);
                }
                options|=labels[i];
            }
            nodes=0;int best=0;
            try{
                while(best<=5 && !possible(bit(m)-1,options,best))best++;
            }catch(Cap&){best=-1;}
            cout<<"["<<best<<","<<nodes<<"]\n";
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);Hit h;h.run();
}
