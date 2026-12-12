#include "common.hpp"
bool vowel(int t){return t<8||t>=60;}
struct Run{
    V z,d;
    Run(int r):z(encode(book[r],nullptr,true)),d(z.size()){
        int prev[128]={}; for(int &t:z)if(t>=68)t-=60;
        for(int i=0;i<int(z.size());i++)d[i]=i+1-prev[z[i]],prev[z[i]]=i+1;
    }
};
int prefix(const Run&x,int a,const V&q,const V&d){
    for(int j=0;j<int(q.size());j++){
        int g=d[j],t=x.z[a+j],b=x.d[a+j];
        if(g<=j&&t!=x.z[a+j-g])return j;
        if(vowel(t)&&((g<=j||b<=j)&&g!=b))return j;
    }
    return q.size();
}
int pairs(const int*x,const V&q,bool rev){
    int l=q.size();
    for(int b=1;b<l;b++){
        int j=rev?l-1-b:b;
        for(int c=0;c<b;c++){
            int i=rev?l-1-c:c;
            if(q[i]==q[j]?x[i]!=x[j]:(x[i]==x[j]&&vowel(x[i])))return b;
        }
    }
    return l;
}
V dist(const V&q){
    V d;int prev[83]={};int j=0;
    for(int x:q){j++;d.push_back(j-prev[x]);prev[x]=j;}
    return d;
}
int main(){
    load();vector<Run> runs;
    for(int i=0;i<50;i++)runs.emplace_back(i);
    ifstream f(D+"plants");
    for(int t=0;t<48;t++){
        int m,r,a,l,j;f>>m>>r>>a>>l>>j;
        V y(l),d(l);
        for(int &x:y)f>>x;
        for(int &x:d)f>>x;
        for(auto &q:{y,d}){
            int h=prefix(runs[r],a,q,dist(q));
            assert(h==pairs(runs[r].z.data()+a,q,false));
            if(q==y)assert(h==l);
        }
    }
    ifstream atlas(D+"atlas");
    ofstream out(O+"free.tsv");
    out<<"leg panel start length placements hits best_prefix runo offset\n";
    auto scan=[&](int k,int p,int i,int l){
        auto it=wire[0][p].begin()+i;
        V q(it,it+l),d=dist(q);
        int n=0,ok=0,best=0,br=-1,ba=-1;
        for(int r=0;r<50;r++){
            auto &x=runs[r];
            for(int a=0;a+l<=int(x.z.size());a++){
                int b=prefix(x,a,q,d);
                assert((b==l)==(pairs(x.z.data()+a,q,true)==l));
                if(k>=0)assert(b==pairs(x.z.data()+a,q,false));
                if(b>best)best=b,br=r+1,ba=a;
                n++;ok+=b==l;
            }
        }
        out<<k<<' '<<p<<' '<<i<<' '<<l<<' '<<n<<' '<<ok<<' '<<best<<' '<<br<<' '<<ba<<endl;
    };
    for(int k=0;k<36;k++){
        int p,i,l;atlas>>p>>i>>l;assert(atlas);
        scan(k,p,i,l);
    }
    for(int p=0;p<9;p++)for(int i=0;i+25<=int(wire[0][p].size());i++)scan(-1,p,i,25);
    cout<<elapsed()<<endl;
}
