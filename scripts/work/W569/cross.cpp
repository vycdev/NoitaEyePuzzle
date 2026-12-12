// Verify a source-endpoint search with W556's independent block oracle.
#include "bands.hpp"
#include <chrono>
#include <array>
using Clock=chrono::steady_clock;
struct Audit: Bands{
    using Bands::Bands;
    Clock::time_point start=Clock::now();
    vector<int> occurrences[83];
    int freq[83][151]={};
    long long outer=0;
    int count(int x,int a,int b){return freq[x][b]-freq[x][a];}
    template<int D> int list(int i,int p,int slack,int limit,int *buf){
        int nbuf=0;
        for(int j=i;j!=i+D*(slack+1);j+=D){
            if(forced[j]>=0 && s[forced[j]]!=s[p])continue;
            buf[nbuf++]=j;
            int k=D==1?count(v[j],j,limit):count(v[j],limit,j+1);
            if(forced[j]>=0 || k==1)break;
        }
        return nbuf;
    }
    bool visit(int a,int b,int l,int r){
        if(++outer>500000000 || (!(outer%262144) && Clock::now()-start>chrono::seconds(900)))throw Capped();
        if(l==r)return true;
        int slack=b-a-r+l;
        if(slack<0)return false;
        int left[150],right[150];
        int u=list<1>(a,l,slack,b,left);
        if(!u)return false;
        int z=list<-1>(b-1,r-1,slack,a,right);
        if(!z)return false;
        bool f=u<z || (u==z && count(v[left[0]],a,b)>=count(v[right[0]],a,b));
        if(min(u,z)>1){
            int p=l;
            for(int i=a;p<r && i<b;i+=width){
                int end=min(i+width,b);
                p=longest(i,p,end);
                if(p+b-end<r)return false;
            }
        }
        int *options=f?left:right;
        for(int k=0;k<(f?u:z);++k){
            int i=options[k];
            bool added=forced[i]<0;
            if(added)for(int j:occurrences[v[i]])forced[j]=f?l:r-1;
            if(f?visit(i+1,b,l+1,r):visit(a,i,l,r-1))return true;
            if(added)for(int j:occurrences[v[i]])forced[j]=-1;
        }
        return false;
    }
    void run(){
        assert(n<150);
        for(int i=0;i<n;++i){
            occurrences[v[i]].push_back(i);
            for(int j=0;j<83;++j)freq[j][i+1]=freq[j][i]+(v[i]==j);
        }
        int ans=-1;
        try{ans=visit(0,n,0,m);}catch(Capped&){}
        cout<<ans<<" "<<outer<<" "<<local<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    }
};
int main(){
    string s;
    int n;
    while(cin>>s>>n){
        vector<int> v(n);
        for(int &x:v)cin>>x;
        Audit(v,s,18).run();
    }
}
