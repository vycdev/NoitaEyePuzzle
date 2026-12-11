// Second detector: each unequal pair of predecessor distances imposes a
// lower bound on the next compatible start. Only emit when that bound rises.
#include <algorithm>
#include <array>
#include <vector>
using namespace std;

extern "C" int distances(const int* text, const int* lengths, int* dest, int cap) {
    array<const int*,9> row;
    array<vector<int>,9> gap;
    int cut[9]={}, total=0;
    for(int i=0;i<9;i++){
        row[i]=text;
        int last[83];
        fill(last,last+83,-10000);
        for(int t=0;t<lengths[i];t++){
            int a=text[t];
            gap[i].push_back(last[a]<0?10000:t-last[a]);
            last[a]=t;
        }
        text+=lengths[i];
        for(int j=0;j<i;j++){
            int k=0;
            while(k<min(lengths[i],lengths[j]) && row[i][k]==row[j][k]) ++k;
            cut[i]=max(cut[i],k);
        }
    }
    for(int i=0;i<9;i++) for(int j=i+1;j<9;j++)
    for(int d=cut[j]-lengths[i]+24; d<=lengths[j]-cut[i]-24;d++){
        int s=max(cut[i],cut[j]-d), end=min(lengths[i],lengths[j]-d);
        for(int t=s;t<=end;t++){
            int bound=t+1;
            if(t<end){
                int a=gap[i][t], b=gap[j][t+d];
                if(a==b) continue;
                bound-=min(a,b);
                if(bound<=s) continue;
            }
            if(t-s>=24){
                int literal=0,repeats=0;
                for(int x=s;x<t;x++){
                    literal+=row[i][x]==row[j][x+d];
                    repeats+=gap[i][x]<=x-s;
                }
                if(repeats>=3 && literal*4<=t-s){
                    if(total==cap) return -1;
                    for(int v:{i,s,j,s+d,t-s}) *dest++=v;
                    ++total;
                }
            }
            s=bound;
        }
    }
    return total;
}
