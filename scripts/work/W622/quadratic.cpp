#include "walk.hpp"
// Forward starts at h+x[0]. Inverse instead works from common unshifted
// terminal y with an input translation on each root table.
void advance(const Panel& raw, int a,int b,const vector<Table> &cube){
    Panel links=raw;
    for(auto &v:links){
        for(int i=0;i<int(v.size());i++){
            int x=v[i];
            int next=i+1<int(v.size())?v[i+1]:0;
            v[i]=(a*x*x+b*x+next)%p;
        }
    }
    for(int c=1;c<p;c++){
        const auto &t=cube[c];
        int counts[9]={};
        for(int bias=0;bias<p;bias++){
            State left={},right={};
            walk(left,links[0],t);walk(right,links[1],t);
            counts[0]+=p;
            for(int h=0;h<p;h++){
                int y=left[(h+raw[0][0])%p];
                if(y!=right[(h+raw[1][0])%p])continue;
                counts[1]++;
                for(int j=2;j<9;j++){
                    int z=(h+raw[j][0])%p;
                    for(int d:links[j])z=t[d][z];
                    if(z!=y)break;
                    ++counts[j];
                }
            }
            for(auto &v:links)for(int &x:v)if(++x==p)x=0;
        }
        for(int n:counts)cout<<n<<' ';
        cout<<'\n';
    }
}
void undo(const Panel& raw,int a,int b,const vector<Table> &inv){
    // After undoing t, leave the state shifted by x[t]. Remove it
    // just before the next inverse application, or at the very end.
    int P[83];
    for(int i=0;i<p;i++)P[i]=i*(b+a*i)%p;
    Panel rev;
    for(int j=0;j<9;j++){
        int carry=0;
        for(auto it=raw[j].rbegin();it!=raw[j].rend();it++){
            rev[j].push_back((P[*it]+carry)%p);
            carry=*it;
        }
    }
    for(int c=1;c<p;c++){
        const auto &t=inv[c];
        int hist[9]={};
        for(int z=0;z<p;z++){
            State a0={},a1={};
            walk(a0,rev[0],t);walk(a1,rev[1],t);
            hist[0]+=p;
            for(int y=0;y<p;y++){
                int h=(a0[y]+p-raw[0].front())%p;
                if((a1[y]+p-raw[1].front())%p!=h)continue;
                ++hist[1];
                for(int j=2;j<9;j++){
                    int v=y;
                    for(auto ix:rev[j])v=t[ix][v];
                    if((v+p-raw[j].front())%p!=h)break;
                    hist[j]++;
                }
            }
            for(auto &v:rev)for(int &d:v)d=d==p-1?0:d+1;
        }
        for(int n:hist)cout<<n<<' ';
        cout<<'\n';
    }
}
int main(){
    int back,a,lo,hi;
    while(cin>>p>>back>>a>>lo>>hi){
        Panel raw;
        for(auto &r:raw){
            int n;cin>>n;
            r.resize(n);
            for(int &x:r)cin>>x;
        }
        vector<Table> tabs(p);
        for(int c=1;c<p;c++){
            int root[83]={};
            for(int x=0;x<p;x++)root[c*x*x*x%p]=x;
            for(int d=0;d<p;d++)for(int x=0;x<p;x++){
                tabs[c][d][x]=back?root[(x+p-d)%p]:(c*power(x,3)+d)%p;
            }
        }
        for(int b=lo;b<hi;b++){
            if(back)undo(raw,a,b,tabs);
            else advance(raw,a,b,tabs);
        }
        cout.flush();
    }
}
