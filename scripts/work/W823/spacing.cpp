#include "streams.hpp"
#include <bitset>
#include <cstring>
// The hidden count includes a warm-up. Any extension may keep the
// count or increase it by one. Consecutive visits i,j to a letter
// need the same column at counts a,b with a<=b<=a+j-i.
using Mask=bitset<320>;
struct Edge{uint16_t l,r;};
struct Relax {
    Timer tm;
    int space,n,hi;
    const Text &book;
    U x[64][320]{};
    // A uses all matching count pairs. B uses a separate reverse
    // index of possible earlier counts by column.
    vector<Edge> link[64][64];
    Mask earlier[64][82];
    Mask initial,active[65];
    int last[30];
    I visits[65]{}, rejected[65]{}, stops=0, possible=0;
    Bits digest=0;
    Relax(Timer tm,int space,int hi,const Text &book,const Text &y,bool alt,const Stream &q,int orient)
        : tm(tm),space(space),n(y.size()),hi(hi),book(book){
        assert(hi+n<=320 && n<=64);
        fill(last,last+30,-1);
        for(int a=0;a<=hi;a++)initial.set(a);
        for(int t=0;t<n;t++){
            for(int a=0;a<=hi+t;a++){
                int k=81*t+a;
                x[t][a]=(orient?q.list:q.inv)[k][y[t]];
                if(alt) earlier[t][x[t][a]].set(a);
            }
            if(!alt)for(int i=0;i<t;i++)for(int a=0;a<=hi+i;a++)
                for(int b=a;b<=a+t-i;b++)if(x[i][a]==x[t][b])
                    link[i][t].push_back({uint16_t(a),uint16_t(b)});
        }
    }
    void visit(int p,int t){
        if(p+n-t>int(book.size())){++stops;return;}
        if(t==n){++possible;digest=digest*65537+p;return;}
        int c=book[p],i=last[c];
        if(c==space)visit(p+1,t);
        ++visits[t];
        Mask m=t?(active[t-1]|(active[t-1]<<1)):initial;
        if(i>=0){
            Mask good;
            for(auto e:link[i][t]) if(active[i][e.l]) good[e.r]=1;
            m&=good;
            if(m.none()){++rejected[t];return;}
        }
        active[t]=m;
        last[c]=t;
        visit(p+1,t+1);
        last[c]=i;
    }
    // B tries the next nonspace directly on omission. Enumerate
    // current counts and test earlier candidates by interval.
    struct Set{
        Bits words[5]{};
        void set(int k){words[k>>6]|=bit(k&63);}
    };
    Set valid[64];
    Bits bycol[64][82][5]{};
    void other(int p,int t){
        if(t==n){++possible;digest=digest*65537+p;return;}
        if(int(book.size())-p<n-t){++stops;return;}
        if(book[p]==space){
            if(int(book.size())-p==n-t)++stops;
            else{
                assert(book[p+1]!=space);
                add(p+1,t);
            }
        }
        add(p,t);
    }
    void add(int p,int t){
        int c=book[p],i=last[c];
        ++visits[t];
        Set row;
        Bits any=0,carry=0;
        for(int j=0;j<5;j++){
            Bits w=t?valid[t-1].words[j]:(hi>=64*j?through(min(63,hi-64*j)):0);
            Bits vals=t?(w|(w<<1)|carry):w;
            carry=w>>63;
            if(i>=0){
                Bits good=0;
                for(Bits work=vals;work;work&=work-1){
                    int k=__builtin_ctzll(work),b=j*64+k;
                    auto col=bycol[i][x[t][b]];
                    int lo=max(0,b-(t-i));
                    bool ok=(col[j]&valid[i].words[j]&through(k)&(~Bits(0)<<max(0,lo-j*64)));
                    if(!ok && lo<64*j)ok=(col[j-1]&valid[i].words[j-1]&(~Bits(0)<<(lo&63)))!=0;
                    if(ok) good|=bit(k);
                }
                vals=good;
            }
            row.words[j]=vals;any|=vals;
        }
        if(!any){++rejected[t];return;}
        valid[t]=row;
        last[c]=t;
        other(p+1,t+1);
        last[c]=i;
    }
    void run(bool alt,bool single){
        if(alt)for(int i=0;i<n;++i)for(int c=0;c<82;++c)
            for(int k=0;k<320;k++)if(earlier[i][c][k])bycol[i][c][k>>6]|=bit(k&63);
        for(int p=0;p+n<=int(book.size());p++){
            if((p&8191)==0)tm.check();
            if(alt)other(p,0);else visit(p,0);
            if(single)break;
        }
        cout<<' '<<possible<<' '<<digest<<' '<<stops;
        for(int i=0;i<n;i++)cout<<' '<<visits[i]<<' '<<rejected[i];
        cout<<' '<<seconds()<<endl;
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==2);
    Timer tm{500};
    bool alt=string(argv[1])=="B";
    int size,space,count,single;
    map<I,Stream> streams;
    while(cin>>size>>space>>count>>single){
        Text book(size);
        for(auto &c:book){int v;cin>>v;c=v;}
        while(count--){
            string tag;
            int stop,dir,hi,n;
            cin>>tag>>stop>>dir>>hi>>n;
            Text y(n);
            for(auto &c:y){int v;cin>>v;c=v;}
            assert(cin);
            streams.try_emplace(stop,alt,stop,68);
            auto task=make_unique<Relax>(tm,space,hi,book,y,alt,streams.at(stop),dir);
            cout<<tag;
            task->run(alt,single);
        }
    }
    assert(cin.eof());
}
