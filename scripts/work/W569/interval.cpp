// Two-ended subsequence decision for rank equality => letter equality.
// Forced edges are safe to consume immediately since no new constraint
// reaches the remaining cells. Interior bounds forget only cross-block ties.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Limit{};
struct Check{
    int rev,n,m,width;
    int v[150],later[150],earlier[150],mate[83];
    int freq[83][151]={};
    string s;
    long long nodes=0,local=0;
    Clock::time_point start=Clock::now();
    int block(int p,int q,int a,int end){
        ++local;
        while(p<q && a<end){
            int x=v[p];
            if(mate[x]>=0){
                a+=s[a]==s[mate[x]];
                ++p;
            }else if(later[p]>=q){
                ++a;++p;
            }else{
                mate[x]=a;
                int b=block(p+1,q,a+1,end);
                mate[x]=-1;
                if(b==end || b>=a+q-p-1)return b;
                return max(b,block(p+1,q,a,end));
            }
        }
        return a;
    }
    bool visit(int p,int q,int a,int b){
        if(++nodes>1000000000LL || (nodes%65536==0 && Clock::now()-start>chrono::seconds(750)))throw Limit();
        while(a<b){
            if(q-p<b-a)return false;
            int x=v[p],y=v[q-1];
            if(mate[x]>=0 || later[p]>=q){
                a+=mate[x]<0 || s[a]==s[mate[x]];
                ++p;
            }else if(mate[y]>=0 || earlier[q-1]<p){
                b-=mate[y]<0 || s[b-1]==s[mate[y]];
                --q;
            }else break;
        }
        if(a==b)return true;
        int reach=a;
        for(int i=p;i<q && reach<b;i+=width){
            int end=min(q,i+width);
            reach=block(i,end,reach,b);
            if(q-end<b-reach)return false;
        }
        int x=v[p],y=v[q-1];
        bool left=freq[x][q]-freq[x][p]>=freq[y][q]-freq[y][p];
        int z=left?x:y;
        mate[z]=left?a:b-1;
        bool ok=visit(p+left,q-!left,a+left,b-!left);
        mate[z]=-1;
        return ok || visit(p+left,q-!left,a,b);
    }
    void run(){
        width=rev?22:18;
        m=s.size();
        assert(n<150);
        for(int i=0;i<n;++i)cin>>v[i];
        if(rev){reverse(s.begin(),s.end());reverse(v,v+n);}
        fill(mate,mate+83,-1);
        for(int i=0;i<n;++i){
            earlier[i]=i-1;
            while(earlier[i]>=0 && v[earlier[i]]!=v[i])--earlier[i];
            later[i]=i+1;
            while(later[i]<n && v[later[i]]!=v[i])++later[i];
            for(int j=0;j<83;++j)freq[j][i+1]=freq[j][i]+(v[i]==j);
        }
        int ans=-1;
        try{ans=visit(0,n,0,m);}catch(Limit&){}
        cout<<ans<<" "<<nodes<<" "<<local<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    }
};
int main(){
    while(true){
        Check q;
        if(!(cin>>q.rev>>q.s>>q.n))break;
        q.run();
    }
}
