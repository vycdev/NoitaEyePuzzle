// Direct forward generator versus backwards suffix recurrence.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Row=vector<int>;
using Bits=array<unsigned char,140>;

struct Stats {
    int valid=0, shortfall=0, cut=0, least=999, most=0, errors=999, fits=0, bestR=0, bestI=0;
    void observe(int r,int i,int count,int cost){
        valid++;
        least=min(least,count); most=max(most,count);
        if(cost<errors || (cost==errors && make_pair(r,i)<make_pair(bestR,bestI))){
            errors=cost; bestR=r; bestI=i;
        }
        fits+=cost==0;
    }
    void dump() const{
        cout<<valid<<' '<<shortfall<<' '<<cut<<' '<<least<<' '<<most<<' '
            <<errors<<' '<<fits<<' '<<bestR<<' '<<bestI<<'\n';
    }
};

int direct(const Bits& b,const Row& y){
    int counts[128][2]={};
    int cost=0;
    for(int j=0;j<int(y.size());j++){
        auto &c=counts[y[j]];
        cost+=c[b[j]]<c[1-b[j]];
        c[b[j]]++;
    }
    return cost;
}

int main(){
    int n;
    cin>>n;
    for(int trial=0;trial<n;trial++){
        int m,want;
        cin>>m>>want;
        Bits b{};
        Row y(m);
        for(int j=0;j<m;j++){int t;cin>>t;b[j]=t;}
        for(int &v:y)cin>>v;
        assert(direct(b,y)==want);
    }
    vector<Row> ys(9);
    vector<vector<Row>> repeats(9);
    for(int h=0;h<9;h++){
        int m;cin>>m;
        ys[h].resize(m);
        Row pos[128];
        for(int j=0;j<m;j++){
            int v;cin>>v;
            assert(v>=0 && v<128);
            ys[h][j]=v;pos[v].push_back(j);
        }
        for(auto &p:pos)if(p.size()>1)repeats[h].push_back(p);
    }
    for(int lang=0;lang<2;lang++){
        vector<Row> runs(50);
        for(auto &s:runs){
            int m;cin>>m;
            s.resize(m);
            for(auto &v:s)cin>>v; // v = 2*codepoint + vowel indicator
        }
        assert(cin);
        for(int arm:{1,0}){
            Stats stats[9];
            int longest=0;
            for(int r=0;r<50;r++){
                auto &s=runs[r];
                int n=s.size();
                string one,two;
                for(int i=n-1;i>=0;i--){
                    // Build prefix bits from the right, skipping the second in a pair.
                    bool pair=i+1<n && s[i]==s[i+1];
                    string cur=(s[i]%2==arm?"10":"0");
                    cur+=pair?"0"+two:one;
                    if(cur.size()>135)cur.resize(135);
                    two.swap(one);one.swap(cur);
                    int freeRun=0;
                    while(freeRun<int(one.size()) && one[freeRun]=='0')freeRun++;
                    longest=max(longest,freeRun);
                    Bits b{};
                    int sums[141]={};
                    int len=0, prev=-1;
                    for(int j=i;j<n && len<135;j++){
                        if(prev==s[j])prev=-1;
                        else{
                            prev=s[j];
                            if(prev%2==arm)b[len++]=1;
                        }
                        b[len++]=0;
                    }
                    assert(int(one.size())==min(135,len));
                    for(int j=0;j<int(one.size());j++){
                        assert(one[j]=='0'+b[j]);
                        sums[j+1]=sums[j]+b[j];
                    }
                    for(int h=0;h<9;h++){
                        auto &a=stats[h];
                        int m=ys[h].size();
                        if(m>len){a.shortfall++;continue;}
                        if(b[m-1]){a.cut++;continue;}
                        int e=direct(b,ys[h]);
                        int independent=0;
                        for(auto &p:repeats[h]){
                            int ones=0;
                            for(int j:p)ones+=one[j]=='1';
                            independent+=min(ones,int(p.size())-ones);
                        }
                        assert(e==independent);
                        assert(sums[m]==count(one.begin(),one.begin()+m,'1'));
                        a.observe(r+1,i,sums[m],e);
                    }
                }
            }
            cout<<longest<<'\n';
            for(auto &a:stats)a.dump();
        }
    }
}
