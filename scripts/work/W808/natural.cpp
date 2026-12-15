#include "natural.h"
using Clock=chrono::steady_clock;
void tests(Source& r,const Book& book,Banks27& bank,int count){
    r.test=true;
    for(int i=0;i<count;i++){
        Nine actual;
        book.sample(r,actual);
        assert(actual==read_nine(1));
        Perm S,R;
        read_exact(S);
        U n;read_exact(n);
        assert(bank.count(S)==n);
        for(int j=0;j<3;j++){
            U rank;read_exact(rank);
            bank.unrank(R,rank);
            for(int t=0;t<27;t++)assert(R[t]==getchar());
        }
    }
    assert(getchar()==EOF);
}
int main(int argc,char** argv){
    assert(argc==6);
    auto start=Clock::now();
    Source r(stoull(argv[1]));
    int fixed=stoi(argv[2]),n=stoi(argv[3]),seconds=stoi(argv[4]),target=stoi(argv[5]);
    Bases B;read_exact(B);
    Book book;
    Banks27 bank;
    if(fixed<0){tests(r,book,bank,n);return 0;}
    int exact[4]{},band[4]{},seams[4]{};
    Draw a;
    a.A=27;
    int j=0;
    for(;j<n;j++){
        if(j%1000==0){
            if(j%100000==0){
                cerr<<j;
                for(auto m:exact)cerr<<" "<<m;
                cerr<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
                cout.flush();
            }
            if(chrono::duration<double>(Clock::now()-start).count()>=seconds)break;
            if(*min_element(exact,exact+4)>=target)break;
        }
        book.sample(r,a.text);
        bank.draw(r,a.k);
        for(int f:{1,3})for(int b:{0,1}){
            int cell=f-1+b;
            Rule rule{b,fixed?4+j%2:0,f};
            if(!rule.legal(a,B)){seams[cell]++;continue;}
            auto pi=rule.mapping(a,B,r);
            auto rows=rule.simulate(a,B,pi);
            int g=0;
            for(auto& row:rows)for(int d=2;d<=12;d+=2){
                for(int t=51;t+d<int(row.size());t++)g+=row[t]==row[t+d];
            }
            if(g<42 || g>48)continue;
            exact[cell]+=g==45;
            band[cell]++;
            rule.replay(a,B,pi,rows);
            auto check=direct(rows,B);
            int gc=0;for(auto u:check[0])gc+=u[2];
            assert(gc==g && check==measure(rows,signs(B)));
            uint32_t seq=j;
            assert(fwrite(&seq,4,1,stdout)==1);
            putchar(cell);
            assert(fwrite(&check,sizeof(check),1,stdout)==1);
        }
    }
    cerr<<"end "<<j;
    for(auto g:{exact,band,seams})for(int i=0;i<4;i++)cerr<<" "<<g[i];
    cerr<<endl;
}
