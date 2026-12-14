#include "scatter.hpp"
#include <random>
#include <sys/resource.h>

vector<Pattern> required(bool second){
    vector<Pattern> all;
    for(int id=0;id<12;id++){
        int y[64];
        for(auto& c:y) cin>>c;
        for(int a=0;a<82;a++) for(int b=0;b<82;b++) if(a||b){
            Pattern p;
            p.group=id*4+2*(a%2)+b%2;
            if(second){
                int h[64]={1};
                for(int t=1;t<64;t++) h[t]=((82-a)*h[t-1]+(t>1?(82-b)*h[t-2]:0))%82;
                for(int t=0;t<64;t++){
                    int z=0;
                    for(int i=0;i<=t;i++) z+=h[i]*y[t-i];
                    p.d[t]=z%82;
                }
            }else{
                int prev=0,last=0;
                for(int t=0;t<64;t++){
                    int k=(y[t]+(82-a)*last+(82-b)*prev)%82;
                    p.d[t]=k;prev=last;last=k;
                }
            }
            all.push_back(p);
        }
    }
    return all;
}

void controls(){
    int m=4;
    long long n=0,passed=0;
    for(int left=0;left<64;left++) for(int right=0;right<64;right++){
        Window u{},v{};
        for(int t=0;t<64;t++){
            u.letters[t]=(left>>(2*(t%3)))&3;
            v.letters[t]=(right>>(2*(t%3)))&3;
        }
        u.init();v.init();
        assert(matchA(u.letters,v.letters)==matchB(u,v));
        array<int,4> order={0,1,2,3};
        set<int> allowed;
        do{
            int id=0;
            for(int t=0;t<3;t++) id|=((order[u.letters[t]]-order[v.letters[t]]+m)%m)<<(2*t);
            allowed.insert(id);
        }while(next_permutation(order.begin(),order.end()));
        Index ix;
        array<bool,8> parity{};
        for(int c=0;c<16;c++){
            int k=0;
            for(int t=0;t<3;t++) k|=(((c>>u.letters[t])^(c>>v.letters[t]))&1)<<t;
            parity[k]=true;
        }
        bit desired=0;
        for(int k=0;k<8;k++){
            if(parity[k]) desired|=bit(1)<<k;
            for(int t=0;t<64;t++) ix.rhs[t]|=bit((k>>(t%3))&1)<<k;
        }
        assert(ix.forest(u.letters,v.letters,255)==desired);
        assert(ix.gaussian(u.letters,v.letters,255)==desired);
        for(int k=0;k<64;k++){
            word64 d;
            for(int t=0;t<64;t++) d[t]=(k>>(2*(t%3)))&3;
            bool ok=full(u.letters,v.letters,d,m)==3;
            assert(ok==bool(allowed.count(k)));
            n++;passed+=ok;
        }
    }
    // Supplied plants with a repeated edge. Last rank changed by two.
    int trials;cin>>trials;
    for(int t=0;t<trials;t++){
        Window u{},v{};
        word64 d;
        for(auto w:{&u.letters,&v.letters,&d}) for(auto& x:*w){
            int c;cin>>c;x=c;
        }
        u.init();v.init();
        assert(matchA(u.letters,v.letters)==matchB(u,v));
        assert(full(u.letters,v.letters,d,82)==3);
        d[63]=(d[63]+2)%82;
        assert(full(u.letters,v.letters,d,82)==0);
        Index ix;
        for(int i=0;i<64;i++) ix.rhs[i]=d[i]%2;
        assert(ix.forest(u.letters,v.letters,1)&&ix.gaussian(u.letters,v.letters,1));
    }
    cout<<"controls "<<n<<' '<<passed<<' '<<trials<<endl;
}

int main(int argc,char** argv){
    assert(argc>=2);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(argv[1][0]=='C'){controls();return 0;}
    bool second=argv[1][0]=='B';
    Index index;
    vector<Pattern> all=required(second);
    index.build(all,second);
    cout<<"index "<<all.size()<<' '<<index.buckets.size()<<endl;
    int maxrows=argc>2?atoi(argv[2]):1000000;
    auto elapsed=[](){return double(clock())/CLOCKS_PER_SEC;};
    string lang;
    while(cin>>lang){
        size_t size;
        cin>>size;
        vector<Window> words(size);
        bit total=0;
        for(auto& w:words){
            string s;
            cin>>w.wt>>s;
            assert(s.size()==64);
            for(int j=0;j<64;j++) w.letters[j]=s[j]-'A';
            w.init();
            total+=w.wt;
        }
        Results acc;
        bit done=0;
        int lim=min(int(size),maxrows);
        const int steps=256;
        for(int lo=0;lo<lim;lo+=steps){
            int hi=min(lim,lo+steps);
            if(second) score<true>(index,words,lo,hi,acc);
            else score<false>(index,words,lo,hi,acc);
            for(int j=lo;j<hi;j++) done+=words[j].wt;
            acc.pairs=done*done;
            if(hi==int(size)) assert(done==total);
            if(hi==lim || hi%(steps*16)==0 || elapsed()>1480){
                cout<<lang<<" "<<hi<<" "<<size<<" ";acc.print();
                cout<<" "<<fixed<<setprecision(4)<<elapsed()<<endl;
            }
            if(elapsed()>1480) return 2;
        }
    }
}
