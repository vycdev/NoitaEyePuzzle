#include "common.hpp"
struct Verse{
    V h,b,f,end;
    Verse(int r){
        h=encode(book[r]); b=encode(book[r],nullptr,true);
        for(auto &w:book[r]){
            int k=end.size()+w.size();
            int prev=w[0];
            for(int x:w){
                end.push_back(k);
                f.push_back(x==prev?x+60:x);
                prev=f.back();
            }
        }
    }
};
using A=array<int,3>;
struct Codes{
    int epoch=0,stamp[128]={},ids[128]={};
    void code(const int*s,int n,int*q){
        epoch++;
        for(int i=0;i<n;i++){
            int t=s[i];
            if(stamp[t]!=epoch)stamp[t]=epoch,ids[t]=i;
            q[i]=ids[t];
        }
    }
};
A misses(const Verse&v,int a,const V&y){
    static Codes codes;
    A cost={};
    int q[32],u[32];
    for(int i=0;i<int(y.size());){
        int l=min(int(y.size())-i,v.end[a+i]-a-i);
        assert(l>0&&l<32);
        auto p=y.data()+i;
        codes.code(p,l,q);
        int bad[3],k=0;
        for(auto z:{v.h.data()+a+i,v.b.data()+a+i,v.f.data()+a+i}){
            codes.code(z,l,u);
            bad[k++]=!equal(q,q+l,u);
        }
        // h and b already contain the inherited phase. f starts marked.
        // The opposite plain-start version is built separately.
        int plain[32],last=-1;
        int word=a+i;
        while(word&&v.end[word-1]==v.end[word])word--;
        for(int t=word;t<a+i+l;t++){
            int x=v.b[t]%20;
            last=x==last?x+60:x;
            if(t>=a+i)plain[t-a-i]=last;
        }
        codes.code(plain,l,u);
        int freebad=bad[2]&&!equal(q,q+l,u);
        assert(freebad<=bad[0]&&freebad<=bad[1]);
        cost[0]+=bad[0];cost[1]+=bad[1];cost[2]+=freebad;
        i+=l;
    }
    return cost;
}
// Work backwards from the last piece, comparing each pair directly.
// Toggling the first word-run changes exactly the equal-letter pairs
// with one endpoint in that run and one outside it.
A replay(const Verse&v,int a,const V&y){
    A cost={};
    for(int j=y.size();j;){
        int word=a+j-1;
        while(word&&v.end[word-1]==v.end[word])word--;
        int i=max(word-a,0),b=word+1;
        while(b<v.end[word]&&v.h[b]%20==v.h[word]%20)b++;
        int h=0,l=0,flip=0;
        for(int t=i;t<j;t++)for(int s=i;s<t;s++){
            bool eq=y[s]==y[t];
            h|=eq!=(v.h[a+s]==v.h[a+t]);
            l|=eq!=(v.b[a+s]==v.b[a+t]);
            bool tog=a+s<b&&a+t>=b&&v.h[a+s]%20==v.h[a+t]%20;
            flip|=eq!=((v.h[a+s]==v.h[a+t])^tog);
        }
        cost[0]+=h;cost[1]+=l;cost[2]+=h&&flip;
        j=i;
    }
    return cost;
}
int main(){
    load();vector<Verse> runs;
    for(int r=0;r<50;r++)runs.emplace_back(r);
    ifstream f(D+"plants");
    for(int t=0;t<48;t++){
        int m,r,a,l,j;f>>m>>r>>a>>l>>j;
        V y(l),d(l);
        for(int &x:y)f>>x;
        for(int &x:d)f>>x;
        A u=misses(runs[r],a,y);
        assert(u==replay(runs[r],a,y)&&!u[m]&&!u[2]);
    }
    ofstream out(O+"words.tsv");
    out<<"panel mode min_bad runo start hits\n";
    for(int p=0;p<9;p++){
        auto &q=wire[0][p];A lo={999,999,999},br={},ba={},ok={};
        for(int r=0;r<50;r++){
            auto &v=runs[r];
            for(int a=0;a+q.size()<=v.h.size();a++){
                auto u=misses(v,a,q);
                assert(u==replay(v,a,q));
                for(int m=0;m<3;m++){
                    if(u[m]<lo[m])lo[m]=u[m],br[m]=r+1,ba[m]=a;
                    ok[m]+=!u[m];
                }
            }
        }
        for(int m=0;m<3;m++)out<<p<<' '<<m<<' '<<lo[m]<<' '<<br[m]<<' '<<ba[m]<<' '<<ok[m]<<endl;
    }
    cout<<elapsed()<<endl;
}
