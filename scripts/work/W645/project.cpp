#define LIB_W645
#include "opposite.cpp"
#include <stdexcept>
using namespace std;

struct Export{
    int extra,len,back,m,r,s,prev[140],start[140],width[140],id[140];
    long long nodes=0,count=0;
    const Tape *t;
    Row y;
    void dfs(int j,int p){
        if(++nodes>5000000000LL) throw overflow_error("node cap");
        if(p+len-j+(back?0:extra)>m) return;
        if(j==len){
            if(++count>500000) throw overflow_error("path cap");
            cout<<r<<" "<<(back?m-p:s)<<" ";
            for(int i=0;i<len;++i) cout<<width[back?len-1-i:i];
            cout<<'\n';
            return;
        }
        start[j]=p;
        if(!back){
            int want=prev[j]<0?0:id[prev[j]],v=0;
            for(int q=p;q<t->end[p];++q){
                v=10*v+(t->text[q]-'0');
                if(!want || want==v){
                    id[j]=v;
                    width[j]=q+1-p;
                    dfs(j+1,q+1);
                }
            }
        }else{
            int a=prev[j];
            if(a<0){
                for(int q=t->end[p];q>p;--q){
                    width[j]=q-p;
                    dfs(j+1,q);
                }
            }else if(p+width[a]<=t->end[p] &&
                     !t->text.compare(p,width[a],t->text,start[a],width[a])){
                width[j]=width[a];
                dfs(j+1,p+width[a]);
            }
        }
    }
    void run(Row whole,int n,int d){
        len=n;
        back=d;
        y.assign(whole.begin(),whole.begin()+n);
        if(d) reverse(y.begin(),y.end());
        for(int i=0;i<n;++i){
            if(d) {
                auto k=find(y.begin(),y.begin()+i,y[i]);
                prev[i]=k==y.begin()+i?-1:k-y.begin();
            }else{
                int k=i-1;
                while(k>=0 && y[k]!=y[i]) --k;
                prev[i]=k;
            }
        }
        for(r=0;r<(int)sides[d].size();++r){
            t=&sides[d][r];
            m=t->text.size();
            extra=whole.size()-n;
            for(s=d?extra:0;s+n+(d?0:extra)<=m;++s) dfs(0,s);
        }
    }
};
int main(int argc,char **argv){
    int a,b;
    while(cin>>a>>b && a>=0) input();
    input();
    Export e;
    try{e.run(eyes.at(stoi(argv[1])),stoi(argv[2]),stoi(argv[3]));}
    catch(overflow_error&){return 2;}
    cerr<<e.nodes<<" "<<e.count<<endl;
}
