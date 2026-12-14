// Fixed sizes on the compressed set of free sites. Last pool is a slack
// pool shared by all unobserved names. Edge upper bounds d[i,j] on
// F(j)-F(i) imply upper bounds on other names using sum_x F_x(j)=j.
#include <vector>
#include <algorithm>
#include <cstdint>
#include <ctime>
using namespace std;
struct Problem {
    int w,g,cap;
    clock_t deadline;
    int *out;
    int nodes=0;
    using Graph=vector<int>;
    using State=vector<Graph>;
    bool propagate(State& d){
        bool change=true;
        while(change){
            change=false;
            Graph total(w*w,0);
            for(auto& a:d){
                for(int k=0;k<w;k++){
                    for(int i=0;i<w;i++){
                        if(a[i*w+i]<0)return false;
                        int z=a[i*w+k];
                        for(int j=0;j<w;j++)
                            a[i*w+j]=min(a[i*w+j],z+a[k*w+j]);
                    }
                    if(a[k*w+k]<0)return false;
                }
                for(int i=0;i<w*w;i++)total[i]+=a[i];
            }
            for(int i=0;i<w;i++)for(int j=0;j<w;j++){
                int slack=total[j*w+i]-(i-j);
                if(slack<0)return false;
                for(auto& a:d){
                    int z=slack-a[j*w+i];
                    if(a[i*w+j]>z){a[i*w+j]=z;change=true;}
                }
            }
        }
        return true;
    }
    int search(State d){
        if(nodes>=cap||clock()>=deadline)return -1;
        ++nodes;
        if(!propagate(d))return 0;
        int pos=-1,small=g+1;
        for(int i=0;i<w-1;i++){
            int count=0,x=-1;
            for(int j=0;j<g;j++)if(d[j][i*w+i+1]>0){x=j;count++;}
            if(!count)return 0;
            if(count==1)out[i]=x;
            if(count>1&&count<small)pos=i,small=count;
        }
        if(pos<0)return 1;
        for(int x=0;x<g;x++)if(d[x][pos*w+pos+1]){
            State child=d;
            child[x][(pos+1)*w+pos]=-1;
            int res=search(std::move(child));
            if(res)return res;
        }
        return 0;
    }
};
extern "C" int allocate(int length,int g,const int *counts,int rows,const int *eq,
                        int cap,double time,int *out,int *visited){
    int w=length+1;
    Problem p{w,g,cap,clock_t(clock()+time*CLOCKS_PER_SEC),out};
    Problem::State d(g,Problem::Graph(w*w));
    for(int x=0;x<g;x++){
        for(int i=0;i<w;i++)for(int j=0;j<w;j++)d[x][i*w+j]=max(0,j-i);
        d[x][length]=counts[x]; d[x][length*w]=-counts[x];
    }
    for(int i=0;i<rows;i++){
        int x=*eq++,a=*eq++,b=*eq++,v=*eq++;
        d[x][a*w+b]=min(d[x][a*w+b],v);
        d[x][b*w+a]=min(d[x][b*w+a],-v);
    }
    int result=p.search(std::move(d));*visited=p.nodes;
    return result;
}
