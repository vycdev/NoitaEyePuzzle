#pragma once
#include <functional>
// Independent certificate. Enumerate alignments without using letter
// or reader constraints and only then compare all retained pairs.
bool enumerate_alignments(const int *read,int n,const U *source,int radius,const Key &given) {
    using Alignment=array<signed char,24>;
    set<Alignment> templates;
    Alignment row{};
    function<void(int,int,int)> step=[&](int t,int i,int k){
        if(t==n){templates.insert(row);return;}
        row[t]=i;
        step(t+1,i+1,k);
        if(k){
            row[t]=-1;
            step(t+1,i,k-1);
            step(t+1,i+1,k-1);
            step(t,i+1,k-1);
        }
    };
    step(0,0,radius);
    int known=0,pairs=0,yes=0;
    for(auto &test:templates){
        bool conflict=false;
        for(int i=0;i<n;++i)if(test[i]>=0){
            int c=source[test[i]];
            for(int j=0;j<30;++j)if(given[j])
                conflict|=(c==j)!=(read[i]==given[j]);
            if(conflict)break;
        }
        if(conflict){++known;continue;}
        for(int i=0;i<n;++i)if(test[i]>=0)
            for(int j=0;j<i;++j)if(test[j]>=0)
                conflict|=(source[test[j]]==source[test[i]])!=(read[i]==read[j]);
        if(conflict)++pairs;else ++yes;
    }
    cerr<<n<<" "<<radius<<" "<<templates.size()<<" "<<known<<" "<<pairs<<" "<<yes<<endl;
    return yes>0;
}
