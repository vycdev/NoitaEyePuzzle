// Independent scalar loop over alignments. No offset bitsets.
#include <cstdint>
#include <array>
#include <vector>
#include <algorithm>
using B=unsigned char;

extern "C" void replay(const B *spaces, const int *ends, int nr,
                       const B *y, int w, B *status, B *costs, int *counts){
    int freq[83]={}, hits[83]={};
    std::vector<std::pair<int,int>> pairs;
    std::vector<int> repeated;
    for(int i=0;i<w;i++){
        if(++freq[y[i]]==2) repeated.push_back(y[i]);
        for(int j=0;j<i;j++) if(y[i]==y[j]) pairs.emplace_back(i,j);
    }
    int pure=0,alt=0;
    for(int r=0,base=0;r<nr;base=ends[r++]){
        for(int s=base;s+w<=ends[r];s++){
            auto window=spaces+s;
            bool ok=true;
            for(auto ij:pairs) if(window[ij.first]!=window[ij.second]) {ok=false;break;}
            if(costs){
                std::fill(hits,hits+83,0);
                for(int j=0;j<w;j++) hits[y[j]]+=window[j];
                int cells=0,classes=0,support=0;
                for(int v:repeated) if(hits[v] && hits[v]!=freq[v]){
                    cells+=std::min(hits[v],freq[v]-hits[v]);
                    ++classes;
                    support+=freq[v];
                }
                costs[3*s]=cells; costs[3*s+1]=classes; costs[3*s+2]=support;
                if((cells==0)!=ok) {counts[0]=-1; return;}
            }
            if(!ok) continue;
            pure++;
            int idx[256],k=0;
            for(int j=0;j<w;j++) if(window[j]) idx[k++]=j;
            for(int a=1;a<k;a++) for(int b=0;b<a;b++)
                if((y[idx[a]]==y[idx[b]])!=((a-b)%2==0)) ok=false;
            alt+=ok;
            if(status) status[s]=1+ok;
        }
    }
    counts[0]=pure;counts[1]=alt;
}
