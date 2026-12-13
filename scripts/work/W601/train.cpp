#include "search.h"
int main(){
    deadline=Clock::now()+chrono::minutes(10);
    int id,n;
    string s;
    while(cin>>id>>n>>s){
        V x(n),slot(s.size());
        for(int& v:x)cin>>v;
        for(int& j:slot)cin>>j;
        int lo=1+slot.back(),hi=n-1;
        while(lo<hi){
            int mid=(lo+hi)/2;
            V y(x.begin(),x.begin()+mid+1);
            Search q(s,slot,y);
            if(q.run(999,999))hi=mid;else lo=mid+1;
        }
        V y(x.begin(),x.begin()+lo+1);
        Search q(s,slot,y);
        assert(q.run(999,999));
        cout<<id<<" "<<lo;
        for(int j:q.path)cout<<" "<<j;
        cout<<"\n";
    }
}
