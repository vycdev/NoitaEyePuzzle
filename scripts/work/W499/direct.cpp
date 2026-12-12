// Full local-window verification of slope one. Independent of scan state.
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main(int argc,char **argv) {
    assert(argc==2);
    string prefix=argv[1];
    ifstream input(prefix+".txt");
    vector<int> t;
    int x;
    while(input>>x) t.push_back(x);
    int gear[]={7,6,7,5,6,7,6,8,6,10,5,6,5,7,6,5,9};
    int sum[44]={};
    for(int i=1;i<44;++i) sum[i]=sum[i-1]+gear[(i-1)%17];
    for(int w:{24,26}) {
        long long hist[18][3]={};
        for(int i=0;i+w<=int(t.size());++i) {
            array<unsigned char,26> sig[17]={};
            int k=0,hits=0,rich=0;
            for(int p=0;p<17;++p) {
                unsigned char names[83]={};
                int classes=0,j=0,last=-1;
                for(;j<w;++j) {
                    int c=(t[i+j]+sum[p+j]-sum[p])%83;
                    if(c==last) break;
                    last=c;
                    if(!names[c]) names[c]=++classes;
                    sig[k][j]=names[c];
                }
                if(j<w) continue;
                for(int q=0;q<k;q++) if(sig[k]==sig[q]) {
                    ++hits;
                    rich+=classes<=w-4;
                }
                ++k;
            }
            hist[k][0]++;
            hist[k][1]+=hits;
            hist[k][2]+=rich;
        }
        for(int k=0;k<=17;++k)
            cout<<w<<' '<<k<<' '<<hist[k][0]<<' '<<hist[k][1]<<' '<<hist[k][2]<<'\n';
    }
}
