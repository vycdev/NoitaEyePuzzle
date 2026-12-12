// Independent decision procedure. Forget unconstrained positions except
// for their gap lengths. Each level tries one more group on its own and
// branches on the one with the fewest viable extensions.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Limit{};
struct Search{
    int m,n,k;
    vector<int> t,pos,used;
    vector<array<int,83>> after;
    Clock::time_point start=Clock::now();
    long long nodes=0;
    bool fits(int a,int x){
        int p=-1,prev=-1;
        for(int i:pos){
            int c=t[i]==a?x:used[t[i]];
            if(c<0)continue;
            p+=i-prev;
            if(p>n-m+i)return false;
            p=after[p][c];
            prev=i;
        }
        return p<=n-m+prev;
    }
    bool solve(int count){
        if(!count)return true;
        if(++nodes%1024==0 && Clock::now()-start>chrono::seconds(600))throw Limit();
        int best=-1,lim=84;
        vector<int> keep;
        for(int a=0;a<k;++a)if(used[a]<0){
            vector<int> vals;
            for(int c=82;c>=0;c--)if(fits(a,c)){
                vals.push_back(c);
                if(int(vals.size())>=lim)break;
            }
            if(vals.empty())return false;
            if(int(vals.size())<lim){
                best=a;lim=vals.size();keep.swap(vals);
                if(lim==1)break;
            }
        }
        for(int c:keep){
            used[best]=c;
            if(solve(count-1))return true;
        }
        used[best]=-1;
        return false;
    }
    void run(){
        t.resize(m);used.assign(k,-1);
        for(int i=0;i<m;++i){cin>>t[i];if(t[i]>=0)pos.push_back(i);}
        vector<int> v(n);for(int &x:v)cin>>x;
        after.resize(n+1);after[n].fill(n);
        for(int i=n-1;i>=0;--i){after[i]=after[i+1];after[i][v[i]]=i;}
        int ans=-1;
        try{ans=solve(k);}catch(Limit&){}
        cout<<ans<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    }
};
int main(){
    while(true){
        Search s;
        if(!(cin>>s.m>>s.n>>s.k))break;
        s.run();
    }
}
