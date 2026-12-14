// Pre-index targets by their first two values. Retain the full matched menu
// but never pay the cost of a long comparison where the first pair fails.
#include <cassert>
#include <cstdint>
#include <sstream>
#include <iostream>
#include <vector>
#include <map>
#include <string>
using namespace std;
constexpr uint64_t p=2147483647, a=16807;
constexpr int L=2048, Z=L+128;
struct Test{string group,name;vector<int> v;};
struct Band{
    int lo,hi;
    vector<vector<Test>> pairs;
    Band(int l,int h):lo(l),hi(h),pairs((h-l+1)*(h-l+1)){}
    void add(Test t){
        for(int x:t.v) if(x<lo||x>hi) return; // impossible
        pairs[(t.v[0]-lo)*(hi-lo+1)+t.v[1]-lo].push_back(t);
    }
    void scan(int trial,uint64_t *s,int kind){
        int n=hi-lo+1;
        int y[2*Z+1], *b=y+Z;
        for(int t=-Z;t<=Z;++t){
            if(kind==0)b[t]=n*s[t]/p;
            if(kind==1)b[t]=((n-1)*s[t]+p/2)/p;
            if(kind==2)b[t]=-int(double(n)*(double(s[t])*-4.656612875e-10));
        }
        for(int t=-L;t<=L;t++)for(int d:{1,-1}){
            for(const auto &q:pairs[b[t]*n+b[t+d]]){
                if(q.group=="A4" && !((t==83 && d==1)||(t==0 && d==-1))) continue;
                bool ok=true;
                for(int i=2;i<int(q.v.size());i++) if(b[t+d*i]+lo!=q.v[i]){ok=false;break;}
                if(ok)cout<<trial<<" "<<q.name<<" "<<lo<<" "<<hi<<" "<<"FRD"[kind]<<" "<<t<<" "<<d<<"\n";
            }
        }
    }
};
int main(){
    string line;
    getline(cin,line);
    istringstream seeds(line);
    map<pair<int,int>,Band> bands;
    while(getline(cin,line)){
        istringstream in(line);
        Test q;int l,h,x;
        if(!(in>>q.group>>q.name>>l>>h))continue;
        while(in>>x)q.v.push_back(x);
        assert(q.v.size()>=2 && q.v.size()<=128);
        bands.try_emplace(make_pair(l,h),l,h).first->second.add(q);
    }
    uint64_t z[2*Z+1], *s=z+Z,inv=1407677000;
    assert(inv*a%p==1);
    int trial=0;
    while(seeds>>s[0]){
        for(int t=1;t<=Z;t++){
            s[t]=s[t-1]*a%p;
            s[-t]=s[1-t]*inv%p;
        }
        for(auto &pair:bands)for(int kind=0;kind<3;kind++)pair.second.scan(trial,s,kind);
        trial++;
    }
}
