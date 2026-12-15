// Distinct starting rows after merging the stop-82/83 overlap.
#include "core.hpp"
int main(){
    int count[82]{};
    // Equal descending shuffle rows imply the same swap sequence. The
    // modular distance of corresponding draws can be at most floor((P-1)/i).
    for(i64 delta=1;delta<=(P-1)/81;delta++){
        i64 v=delta;
        for(int i=81;i>=1;i--){
            if(i*min(v,P-v)>=P)break;
            count[i]++;
            v=v*G%P;
        }
    }
    cout<<"{\"remaining\":[";
    for(int i=81;i>=1;i--){
        if(i!=81) cout<<",";
        cout<<count[i];if(!count[i]) break;
    }
    cout<<"],\"orientations\":[";
    vector<Perm> all;
    i64 root=START;
    for(int k=0;k<=65618;k++,root=root*G%P){
        if(k<9)continue;
        i64 s=root;
        Perm q=id();
        for(int i=81;i>=1;i--){
            s=s*G%P;
            swap(q[i+1],q[1+(i*s+P/2)/P]);
        }
        all.push_back(q);
        all.push_back(inv(q));
    }
    sort(all.begin(),all.end());
    cout<<all.size()<<","<<unique(all.begin(),all.end())-all.begin()<<"]}"<<endl;
}
