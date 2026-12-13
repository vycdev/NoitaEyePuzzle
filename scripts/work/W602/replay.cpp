#include <vector>
#include <array>
#include <map>
#include <algorithm>
#include <string>
#include <cassert>
using namespace std;

using Byte=unsigned char;
struct Panel {
    int w;
    vector<vector<int>> idx;
    string data;
    int key(int l,int i,int j)const{return (l*w+i)*w+j;}
    Panel(int width,int n,const char *input): w(width),idx(21*w*w),data(input,n*w){
        // Count differences by separation. A zero vector detects equal bags.
        for(int q=0;q<n;q++){
            auto z=input+q*w;
            for(int gap=1;gap<w;gap++){
                for(int i=0;i+gap<w;i++){
                    int diff[83]={},nonzero=0;
                    for(int l=1;l<=min({20,gap,w-i-gap});l++){
                        int x=z[i+l-1],y=z[i+gap+l-1];
                        if(diff[x]++==0) nonzero++;
                        if(diff[x]==0) nonzero--;
                        if(diff[y]--==0) nonzero++;
                        if(diff[y]==0) nonzero--;
                        if(!nonzero)idx[key(l,i,i+gap)].push_back(q);
                    }
                }
            }
        }
    }
    void test(int a,int b,int *len,int *id,int *counts,int *summary,int cell){
        int l=0,u=-1,v=-1,rep=0,mass=0;
        int offset[136];
        int x=w;
        for(int i=b-1;i>=a;i--) {
            x-=len[i];
            offset[i-a]=x;
            int k=0;
            for(int j=i+1;j<b;j++)if(id[i]==id[j]){
                if(len[i]>l){l=len[i];u=x;v=offset[j-a];}
                if(++k==2)break;
            }
            if(k)mass+=len[i];
            rep+=k==1;
        }
        assert(!x);
        summary[cell]++;
        if(rep<3 || mass<12)return;
        summary[18+cell]++;
        for(int q:idx[key(l,u,v)]){
            string bags[135];
            bool ok=true;
            for(int i=a;i<b && ok;i++){
                string &s=bags[i-a];
                s=data.substr(q*w+offset[i-a],len[i]);
                sort(s.begin(),s.end());
                for(int j=a;j<i;j++)if((id[i]==id[j])!=(s==bags[j-a])){
                    ok=false;
                    break;
                }
            }
            if(ok)counts[q*18+cell]++;
        }
    }
};
static vector<Panel> panels;
extern "C" void init(int *ws,int n,const char *data){
    panels.clear();
    for(int p=0;p<9;p++){
        panels.emplace_back(ws[p],n,data);
        data+=n*ws[p];
    }
}
extern "C" void check(int nr,int *ends,int *len,int *lit,int *ana,int *counts,int *summary){
    int which[136];fill(which,which+136,-1);
    for(int p=0;p<9;p++)which[panels[p].w]=p;
    int low=0;
    for(int r=0;r<nr;low=ends[r++]){
        for(int b=low+1;b<=ends[r];b++){
            int length=0;
            for(int a=b-1;a>=low;a--){
                length+=len[a];
                if(length>135)break;
                int p=which[length];
                if(p>=0){
                    panels[p].test(a,b,len,lit,counts,summary,p);
                    panels[p].test(a,b,len,ana,counts,summary,p+9);
                }
            }
        }
    }
}
