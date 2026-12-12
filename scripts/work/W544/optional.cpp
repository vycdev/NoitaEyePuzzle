#define LOCAL_POOLS
#include "pool.cpp"
using Nine=array<int,9>;

struct Window{
    Mask must,allow;
    int r,i;
};
struct Finnish{
    Packet runs;
    vector<Window> byK[9][69];
    Packet ys;
    Nine minima;
    Mask ban=0,labels=0,conflict[83]={};
    Nine freq[83]={};
    long long eligible=0,passed[9]={},queries=0;
    int low[9]={};
    bool independent;
    void prepare(){
        for(int h=0;h<9;h++){
            const Seq &y=ys[h];
            int n=y.size();
            ban|=bit(y.back());
            for(int j=0;j<n;j++){
                labels|=bit(y[j]);
                freq[y[j]][h]++;
                if(j){
                    conflict[y[j]]|=bit(y[j-1]);
                    conflict[y[j-1]]|=bit(y[j]);
                }
            }
            int top=0;
            for(int x:y)top=max(top,freq[x][h]);
            // No pool can exceed 18 labels (also enforced during enumeration).
            int limit=min(n/2,18*top);
            for(int r=0;r<int(runs.size());r++){
                const auto &s=runs[r];
                for(int i=0;i<int(s.size());i++){
                    Mask a=0,b=0;
                    int countA=0,countB=0;
                    for(int j=0;j<n-minima[h] && i+j<int(s.size());j++){
                        int c=s[i+j];
                        bool fixed=c<128;
                        bool vowel=c<256;
                        if(independent){
                            fixed=c=='A'||c=='E'||c=='I'||c=='O'||c=='U';
                            vowel=fixed||c=='Y'||c==196||c==214;
                        }
                        if(fixed && j && c!=s[i+j-1]){a|=bit(j);countA++;}
                        if(vowel){b|=bit(j);countB++;}
                        int k=n-j-1;
                        if(countA>k)break;
                        if(k<=limit && k<=countB)
                            byK[h][k].push_back({a,b,r,i});
                    }
                }
            }
        }
    }
    bool check(int h,Mask pool,int k){
        const Seq &y=ys[h];
        if(!independent){
            Mask request=0;
            int pos=0;
            for(int a:y){
                if(pool&bit(a))request|=bit(pos);
                else pos++;
            }
            assert(pos==int(y.size())-k);
            for(auto &w:byK[h][k]){
                queries++;
                if(!(w.must&~request) && !(request&~w.allow))return true;
            }
        }else{
            // Read each candidate token by token with no bit-vector comparison.
            for(auto &w:byK[h][k]){
                queries++;
                int j=0,t=w.i;
                const auto &s=runs[w.r];
                while(j<int(y.size())){
                    int c=s[t];
                    if(pool&bit(y[j])){
                        if(!(c=='A'||c=='E'||c=='I'||c=='O'||c=='U'||c=='Y'||c==196||c==214))break;
                        j+=2;
                    }else{
                        if(t>w.i && c!=s[t-1] && (c=='A'||c=='E'||c=='I'||c=='O'||c=='U'))break;
                        j++;
                    }
                    t++;
                }
                if(j==int(y.size()))return true;
            }
        }
        return false;
    }
    void test(Mask pool,Nine totals){
        int order[9];
        for(int h=0;h<9;h++){
            if(totals[h]<minima[h])return;
            order[h]=h;
        }
        eligible++;
        sort(order,order+9,[&](int a,int b){
            return byK[a][totals[a]].size()<byK[b][totals[b]].size();
        });
        for(int d=0;d<9;d++){
            int h=order[d];
            if(!check(h,pool,totals[h]))break;
            passed[d]++;
        }
    }
    void visit(Mask pool,Mask rest,Nine totals,int n){
        assert(n<=18);
        test(pool,totals);
        while(rest){
            int x=(uint64_t)rest?__builtin_ctzll(rest):64+__builtin_ctzll(rest>>64);
            rest^=bit(x);
            Nine newtot=totals;
            for(int h=0;h<9;h++)newtot[h]+=freq[x][h];
            visit(pool|bit(x),rest&~conflict[x],newtot,n+1);
        }
    }
    void dump(){
        cout<<eligible;
        for(auto a:passed)cout<<" "<<a;
        cout<<" "<<queries<<endl;
    }
};

int main(){
    for(int q=0;q<2;q++){
        for(int trial=0;trial<24;trial++){
            Finnish example;
            example.independent=q;
            example.runs={read()};
            auto a=read(),b=read();
            example.ys=Packet(9,a);
            example.minima.fill(1);
            example.prepare();
            assert(example.check(0,bit(80),count(a.begin(),a.end(),80)));
            example.ys[0]=b;
            assert(!example.check(0,bit(80),count(b.begin(),b.end(),80)));
        }
        Finnish data;
        data.independent=q;
        for(int h=0;h<9;h++)data.ys.push_back(read());
        for(int &m:data.minima)cin>>m;
        for(int r=0;r<50;r++)data.runs.push_back(read());
        data.prepare();
        data.visit(0,data.labels&~data.ban,{},0);
        data.dump();
    }
}
