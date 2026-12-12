#include "intersect_lib.hpp"
int main(){
    check_small();
    vector<Column>a(83);
    for(int i=0;i<83;++i){
        string line;cin>>line;assert(line.size()==83);
        a[i]={0,i};
        for(int j=0;j<83;++j)if(line[j]=='1')a[i].b|=Bits(1)<<j;
    }
    set<Bits> previous;
    for(int method:{0,1}){
        auto start=Clock::now();
        Enumeration e;
        try{
            e.run(a,20,54,method);
            cout<<"complete "<<method<<" "<<e.found.size()<<" "<<e.nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
            if(method && !previous.empty())assert(previous==e.found);
            previous=e.found;
            int counts[83]={},overlaps[21]={};
            long long pairs=0;
            for(auto it=e.found.begin();it!=e.found.end();++it){
                Bits u=0;
                for(int k=0;k<83;++k)if((*it>>k)&1){counts[k]++;u|=a[k].b;}
                assert(width(*it)==20 && width(u)<=54);
                for(auto j=e.found.begin();j!=it;++j){
                    if(++pairs>100000000)throw 3;
                    ++overlaps[width(*it & *j)];
                }
            }
            for(int x:counts)cout<<x<<" ";
            cout<<endl;
            for(int x:overlaps)cout<<x<<" ";
            cout<<endl;
        }catch(int reason){cout<<"cap "<<method<<" "<<reason<<" "<<e.nodes<<endl;}
    }
    return 0;
}
