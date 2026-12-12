// use the same validated traversal on a separate decision
#include "intersect_lib.hpp"
int main(){
    check_small();
    vector<Column> a(83);
    for(int i=0;i<83;++i){
        string line;cin>>line;assert(line.size()==83);
        a[i]={0,i};
        for(int j=0;j<83;++j)if(line[j]=='1')a[i].b|=Bits(1)<<j;
    }
    Enumeration e;
    auto start=Clock::now();
    try{
        e.run(a,15,45,1);
        cout<<e.found.size()<<" "<<e.nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    } catch(int reason){cout<<"cap "<<reason<<" "<<e.nodes<<endl;}
}
