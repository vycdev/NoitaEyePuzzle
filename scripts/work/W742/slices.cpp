#include <algorithm>
#include <vector>
#include <cassert>
using namespace std;
// Exact excess required in each cyclic interval of free sites.
extern "C" void slices(int L,int extra,const int *equations,int num,unsigned char *out){
    int w=L+1;
    vector<int> d(w*w);
    for(int i=0;i<w;i++)for(int j=0;j<w;j++)d[i*w+j]=max(0,j-i);
    d[L]=extra;d[w*L]=-extra;
    for(int r=0;r<num;r++){
        int i=*equations++,j=*equations++,v=*equations++;
        d[i*w+j]=min(d[i*w+j],v);
        d[j*w+i]=min(d[j*w+i],-v);
    }
    for(int k=0;k<w;k++)for(int i=0;i<w;i++){
        int c=d[i*w+k];
        for(int j=0;j<w;j++)d[i*w+j]=min(d[i*w+j],c+d[k*w+j]);
    }
    for(int i=0;i<L;i++)for(int j=0;j<L;j++){
        int m=(i>j?extra:0)-d[j*w+i];
        assert(m>=0&&m<=(j-i+L)%L);
        out[i*L+j]=m;
    }
}
extern "C" int excess(int L,int num,const unsigned char **rows){
    int key=-1,worst=0;
    for(int i=0;i<L;i++)for(int j=0;j<L;j++){
        int val=-(j-i+L)%L;
        for(int k=0;k<num;k++)val+=rows[k][i*L+j];
        if(val>worst){key=i*L+j;worst=val;}
    }
    return key;
}
