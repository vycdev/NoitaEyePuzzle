#include "common.hpp"
using Hist=array<int,136>;
Hist freq(const int*s,int n){
    Hist h={};
    for(int i=0;i<n;i++)h[s[i]]++;
    return h;
}
Hist sortedH(Hist h){
    sort(h.begin(),h.end(),greater<int>());
    return h;
}
Hist levels(const Hist&h){
    Hist z={};
    for(int v:h)for(int j=1;j<=v;j++)z[j]++;
    return z;
}
int loss(const Hist&a,const Hist&b){
    int d=0;
    for(int j=0;j<=135;j++)d+=max(0,a[j]-b[j]);
    return d;
}
int top(const Hist&a,int k){return accumulate(a.begin(),a.begin()+k,0);}
void tests(){
    for(int i=0;i<729;i++){
        int id=i;
        Hist a={},b={};
        for(int j=0;j<3;j++){
            a[j]=id%3;id/=3;b[j]=id%3;id/=3;
        }
        int best=99;
        do{best=min(best,loss(a,b));}while(next_permutation(b.begin(),b.begin()+3));
        sort(b.begin(),b.begin()+3);
        do{best=min(best,loss(a,b));}while(next_permutation(b.begin(),b.begin()+3));
        assert(best==loss(levels(a),levels(b))&&best==loss(sortedH(a),sortedH(b)));
    }
    ifstream f(D+"plants");
    for(int t=0;t<48;t++){
        int m,r,a,l,j;f>>m>>r>>a>>l>>j;
        V y(l),d(l),z=encode(book[r],nullptr,m);
        for(int &x:y)f>>x;
        for(int &x:d)f>>x;
        auto h=freq(z.data()+a,l);
        auto q=freq(y.data(),l);
        assert(levels(h)==levels(q)&&sortedH(h)==sortedH(q));
        for(int i=8;i<136;i++)h[i]=0;
        assert(!loss(sortedH(h),sortedH(q)));
    }
}
int main(){
    load();tests();
    ifstream v(O+"vowels.tsv");string line;getline(v,line);
    ofstream out(O+"hist.tsv"),exception(O+"exception.tsv");
    out<<"mode panel top8 min_plain enough8 dominates8 top16 enough16 best_loss runo start\n";
    exception<<"panel runo start total plain top8 vowel_deficit\n";
    for(int p=0;p<9;p++){
        string name;int ceiling,lo,passes;v>>name>>ceiling>>lo>>passes;assert(v);
        auto &q=wire[0][p];int n=q.size();
        auto h=freq(q.data(),n),s=sortedH(h),e=levels(h);
        for(int m=0;m<2;m++){
            int best=999,br=-1,ba=-1,ok8=0,dom=0,ok16=0,minv=999,ex=0;
            for(int r=0;r<50;r++){
                auto z=encode(book[r],nullptr,m);
                Hist u=freq(z.data(),n);
                for(int a=0;a+n<=int(z.size());a++){
                    if(a)u[z[a-1]]--,u[z[a+n-1]]++;
                    int d=loss(levels(u),e);
                    assert(d==loss(sortedH(freq(z.data()+a,n)),s));
                    if(d<best)best=d,br=r+1,ba=a;
                    int plain=top(u,8),total=plain+accumulate(u.begin()+60,u.begin()+68,0);
                    Hist w={};copy_n(u.begin(),8,w.begin());
                    int gap=loss(sortedH(w),s);
                    assert(gap==loss(levels(w),e));
                    minv=min(minv,plain);ok8+=plain<=top(s,8);dom+=!gap;ok16+=total<=top(s,16);
                    if(total<=ceiling){
                        ex++;
                        if(!m)exception<<p<<' '<<r+1<<' '<<a<<' '<<total<<' '<<plain<<' '<<top(s,8)<<' '<<gap<<endl;
                    }
                }
            }
            assert(ex==passes);
            out<<m<<' '<<p<<' '<<top(s,8)<<' '<<minv<<' '<<ok8<<' '<<dom<<' '<<top(s,16)<<' '<<ok16<<' '<<best<<' '<<br<<' '<<ba<<endl;
        }
    }
    cout<<elapsed()<<endl;
}
