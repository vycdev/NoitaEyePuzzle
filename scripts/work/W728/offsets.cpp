// Primary offset screen. Sparse bipartite counts, largest capacities by a frequency histogram.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using Trace = vector<int>;
struct Hist {
    int bins[64]{};
    int distinct=0, peak=0;
    void add(int v) {
        bins[v]++;
        if(v) bins[v-1]--; else distinct++;
        peak=max(peak,v+1);
    }
    // Return the lost mass and improvement available with one extra capacity unit.
    pair<int,int> loss(int capacity,int bonus) {
        int remove=distinct-capacity, total=0, recover=0;
        for(int i=1;remove>0;i++) {
            int take=min(remove,bins[i-1]);
            total+=i*take;
            // Keep the largest 'bonus' of the removed entries.
            recover+=i*(min(remove,bonus)-min(remove-take,bonus));
            remove-=take;
        }
        fill(bins,bins+peak,0);
        peak=distinct=0;
        return {total,recover};
    }
};
struct Scan {
    int weight[27][83]{};
    Hist letter[27],slot[83];
    int touched[64]{};
    int cost(const unsigned char *x,const Trace &ids,int mult){
        for(int j=0;j<int(ids.size());j++) {
            int a=x[4*j], b=ids[j];
            touched[j]=a*83+b;
            int v=weight[a][b]++;
            letter[a].add(v);
            slot[b].add(v);
        }
        int col=0,row=0,gain=0;
        for(int j=0;j<int(ids.size());j++) {
            int a=touched[j]/83,b=touched[j]%83;
            weight[a][b]=0;
            if(letter[a].distinct){
                auto c=letter[a].loss(3*mult,mult);
                row+=c.first;
                gain=max(gain,c.second);
            }
            if(slot[b].distinct) col+=slot[b].loss(mult,0).first;
        }
        return max(row-gain,col);
    }
};

int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    string text;
    int m,n;
    cin>>text>>m;
    for(char &c:text) { assert(c>='A' && c<='['); c-='A'; }
    Scan s;
    while(m--) {
        int scale;
        cin>>n>>scale;
        Trace a((n+3)/4),b(n/4);
        for(int &i:a) cin>>i;
        for(int &i:b) cin>>i;
        assert(cin && a.size()<=64);
        unsigned char const *src=reinterpret_cast<unsigned char const *>(text.data());
        string result(text.size()-n+1,'\0');
        for(int i=0;i<int(result.size());i++) {
            result[i]=s.cost(src+i,a,scale)+s.cost(src+i+3,b,scale);
            if((i&65535)==0 && clock()>900.0*CLOCKS_PER_SEC) return 2;
        }
        cout.write(result.data(),result.size());
    }
    cerr<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
