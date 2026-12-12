// Rank-equality implication, branching on possible endpoint positions.
// No block decomposition. Each text index has a bit, and past selected
// positions filter all subsequent choices on their wire equality class.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Mask=__uint128_t;
using Clock=chrono::steady_clock;
struct Limit{};
struct Check{
    int n,m;
    int v[150];
    string text;
    Mask allowed[83],equal[128];
    int lo[150],hi[150];
    long long nodes=0,prunes=0;
    Clock::time_point start=Clock::now();
    // Return the position of a dominating compatible candidate, or the end
    // of the range, and count the candidates that still have to be tried.
    template<int D> int choices(int i,int p,int slack,int limit,int &count){
        count=0;
        int stop=i+D*slack;
        for(int j=i;j!=stop+D;j+=D){
            Mask mask=allowed[v[j]];
            if(mask&(Mask(1)<<p)){
                ++count;
                if(mask==equal[p] || (D==1?hi[j]>=limit:lo[j]<limit))return j;
            }
        }
        return stop;
    }
    bool visit(int a,int b,int p,int q){
        if(++nodes>4000000000LL || (nodes%262144==0 && Clock::now()-start>chrono::seconds(900)))throw Limit();
        if(p==q)return true;
        int slack=b-a-(q-p);
        if(slack<0)return false;
        int left,right;
        int last=choices<1>(a,p,slack,b,left);
        if(!left)return false;
        int first=choices<-1>(b-1,q-1,slack,a,right);
        if(!right)return false;
        // A bit is attainable after scanning a wire prefix exactly when the
        // previous bit was attainable before a compatible append, or by skip.
        if(min(left,right)>1){
            Mask bits=Mask(1)<<p;
            for(int j=a;j<b;++j)bits|=(bits&allowed[v[j]])<<1;
            if(!(bits&(Mask(1)<<q))){++prunes;return false;}
        }
        bool front=left<=right;
        int i=front?p:q-1;
        for(int j=front?a:b-1;front?j<=last:j>=first;j+=front?1:-1){
            Mask &x=allowed[v[j]],old=x;
            if(!(old&(Mask(1)<<i)))continue;
            x=equal[i];
            bool ok=front?visit(j+1,b,p+1,q):visit(a,j,p,q-1);
            x=old;
            if(ok)return true;
        }
        return false;
    }
    void run(){
        m=text.size();
        assert(m<128 && n<150);
        fill(allowed,allowed+83,~Mask(0));
        for(int i=0;i<n;++i)cin>>v[i];
        for(int i=0;i<n;++i){
            lo[i]=-1;hi[i]=n;
            for(int j=0;j<i;++j)if(v[j]==v[i])lo[i]=j;
            for(int j=n-1;j>i;--j)if(v[j]==v[i])hi[i]=j;
        }
        for(int i=0;i<m;++i){
            equal[i]=0;
            for(int j=0;j<m;++j)if(text[i]==text[j])equal[i]|=Mask(1)<<j;
        }
        int result=-1;
        try{result=visit(0,n,0,m);}catch(Limit&){}
        cout<<result<<" "<<nodes<<" "<<prunes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    }
};
int main(){
    while(true){
        Check c;
        if(!(cin>>c.text>>c.n))break;
        c.run();
    }
}
