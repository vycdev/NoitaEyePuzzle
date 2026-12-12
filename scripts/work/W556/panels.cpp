// DP at physical edges, consuming mandatory letters and optional wildcards.
// A cut is immediately after a consumed cell; an omitted blank goes on the right.
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <array>
using namespace std;
struct Cell{
    int best=10000;
    unsigned long long ways=0;
    void put(int c,unsigned long long n){
        if(c<best){best=c;ways=0;}
        if(c==best)ways+=n;
    }
};
struct Capped{};
struct Chain{
    string s;
    int m,n,budget;
    long long nodes=0;
    vector<int> v;
    vector<Cell> before,after;
    Cell answer;
    int count[83][26]={};
    int peak[83]={};
    Chain(string t,int target):s(t),m(s.size()),budget(target),before(m+1),after(m+1){}
    // Each run of letters incurs sum(group size - largest letter class).
    template<int D> void walk(int i,int j,int cost,unsigned long long ways,int origin){
        if(++nodes>2000000000LL)throw Capped();
        if(cost>budget)return;
        int a=i,b=j;
        while(i>=0 && i<m && j>=0 && j<n && s[i]!=' '){
            int x=v[j],y=s[i]-'A';
            if(++count[x][y]>peak[x])++peak[x];else ++cost;
            i+=D; j+=D;
            if(cost>budget)break;
        }
        if(cost<=budget){
            if(D==-1 && i<0)after[origin].put(cost,ways);
            else if(D==1 && i>=m)answer.put(cost,ways);
            else if(D==1 && j>=n)after[i].put(cost,ways);
            else if(j>=0 && j<n){
                // If this blank was the last consumed cell before a seam,
                // it is the first cell visited in the reverse prefix search.
                if(D==1 || i!=origin-1)walk<D>(i+D,j,cost,ways,origin);
                walk<D>(i+D,j+D,cost,ways,origin);
            }
        }
        while(a!=i){
            i-=D;b=j-D;j=b;
            int x=v[j],y=s[i]-'A';
            if(count[x][y]--==peak[x] && find(count[x],count[x]+26,peak[x])==count[x]+26)--peak[x];
        }
    }
    void panel(vector<int> z,bool last,int remaining){
        v=z;n=v.size();
        fill(after.begin(),after.end(),Cell{});
        for(int i=1;i<m;++i)if(before[i].best<=budget)
            walk<1>(i,0,before[i].best,before[i].ways,0);
        // Entire quote inside one panel.
        int letters=count_if(s.begin(),s.end(),[](char x){return x!=' ';});
        // Don't count incomplete fresh starts again via walk<1>.
        auto saved=after;
        for(int a=0;a+letters<=n;++a)walk<1>(0,a,0,1,0);
        after=saved;
        if(!last){
            int l=0;
            for(int i=1;i<m;++i){
                l+=s[i-1]!=' ';
                if(l>n)break;
                if(letters-l<=remaining)walk<-1>(i-1,n-1,0,1,i);
            }
        }
        before.swap(after);
    }
};
int main(){
    int n,target;
    string s;
    while(cin>>target>>s>>n){
        replace(s.begin(),s.end(),'_',' ');
        vector<vector<int>> panels(n);
        int len,total=0;
        for(auto& row:panels){
            cin>>len;total+=len;
            row.resize(len);
            for(auto& c:row)cin>>c;
        }
        Chain q(s,target);
        try{
            for(int i=0;i<n;++i){
                total-=panels[i].size();
                q.panel(panels[i],i+1==n,total);
            }
        }catch(Capped&){q.answer.best=-1;}
        cout<<q.answer.best<<" "<<q.answer.ways<<" "<<q.nodes<<endl;
    }
}
