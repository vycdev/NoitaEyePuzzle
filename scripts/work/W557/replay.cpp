#include "common.hpp"
using Bytes=vector<unsigned char>;
int main(){
    load();ifstream tok(D+"tokens",ios::binary),pl(D+"plants"),tc(D+"classes",ios::binary);
    ifstream scan(O+"scan.tsv"),n(O+"null.tsv");string line;
    getline(scan,line);getline(n,line);
    ofstream out(O+"prefix.tsv"),bin(D+"conflicts",ios::binary);
    out<<"mode panel runo start best_prefix first_i multiplicity placements\n";
    for(int m=0;m<2;m++){
        vector<V> runs;
        for(auto &r:book){
            V z;
            for(auto &w:r)for(size_t i=0;i<w.size();i++)z.push_back(tok.get());
            assert(tok);runs.push_back(z);
        }
        for(int k=0;k<24;k++){
            int b,r,a,l,j;pl>>b>>r>>a>>l>>j;assert(b==m);
            for(int e=0;e<2;e++){
                V q(l);for(int &x:q)pl>>x;
                auto p=runs[r].data()+a;
                assert(conflict(p,q).first==(e?j:l));
                assert((firsts(p,l)==firsts(q.data(),l))==!e);
            }
        }
        for(int p=0;p<9;p++){
            auto &y=wire[0][p];int l=y.size();
            V code=firsts(y.data(),l);
            int hi=0,lo=200,num=0,best=-1,br=-1,ba=-1,bi=-1,mult=0;
            for(int r=0;r<50;r++){
                auto &z=runs[r];
                for(int a=0;a+l<=int(z.size());a++){
                    auto x=z.data()+a;
                    auto [j,i]=conflict(x,y); // literal pair matrix, lexicographic lower triangle
                    int d=0,u=l;
                    int first[128]={};
                    for(int t=0;t<l;t++){
                        int &k=first[x[t]];
                        if(!k)k=t+1,d++;
                        if(k!=code[t]+1&&u==l)u=t;
                    }
                    assert(u==j&&j<l);
                    bin.put(j);bin.put(i);num++;hi=max(hi,d);lo=min(lo,d);
                    if(j>best)best=j,br=r,ba=a,bi=i,mult=0;
                    mult+=j==best;
                }
            }
            int b,q,count,g,low,high,eq,h;
            scan>>b>>q>>count>>g>>low>>high>>eq>>h;
            assert(scan&&b==m&&p==q&&count==num&&g==uniqueN(y)&&lo==low&&hi==high&&hi<g&&!eq&&!h);
            out<<m<<' '<<p<<' '<<br+1<<' '<<ba<<' '<<best<<' '<<bi<<' '<<mult<<' '<<num<<endl;
            for(int k=1;k<1000;k++) assert(uniqueN(wire[k][p])>hi);
        }
    }
    cout<<"replay "<<elapsed()<<endl;
    // Independent T proof by distinct type maxima on *longest* windows.
    // Every shorter eligible window extends to length 135 within its own runo.
    int minimum=100;
    for(auto &y:wire[0])minimum=min(minimum,uniqueN(y));
    ofstream cert(O+"distinct.tsv");
    cert<<"case max135 changed\n";
    for(int t=0;t<1000;t++){
        int high=0,seen[128]={},changed=0;
        for(auto &r:book){
            V z;int last=-1,rep=0;
            int hist[32][3]={};
            for(auto &w:r){
                int c=tc.get();assert(0<=c&&c<=2&&w.size()<32);
                hist[w.size()][c]++;hist[w.size()][harmony(w)]--;
                changed+=c!=harmony(w);
                for(int x:w){
                    int a=x*3+(x<8?0:c);
                    rep=(a==last?rep+1:0);last=a;
                    int u=2*a+rep%2;
                    z.push_back(u);seen[u]=1;
                }
            }
            for(auto &row:hist)for(int x:row)assert(!x);
            assert(z.size()>=135);
            int freq[128]={},d=0;
            for(int i=0;i<int(z.size());i++){
                if(i>=135)d-=!--freq[z[i-135]];
                d+=!freq[z[i]]++;
                high=max(high,d);
            }
        }
        int k,u,v,h,b,d,eq;n>>k>>u>>v>>h>>b>>d>>eq;
        assert(n&&k==t&&d==accumulate(seen,seen+128,0)&&!u&&!v&&!h&&!b&&!eq);
        assert(high<minimum);
        cert<<t<<' '<<high<<' '<<changed<<'\n';
    }
    assert(tc.peek()==EOF&&tok.peek()==EOF);
    cout<<"all "<<elapsed()<<endl;
}
