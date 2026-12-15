// Minimum common alphabet. Count all 847224 supports twice per trace.
// No coefficients or letters are returned.
#include "missing.hpp"
#include <cstdio>
#include <ctime>
using Data=vector<vector<int>>;
constexpr int N=42*41*41*12;
constexpr uint32_t FULL=(1u<<24)-1;
inline int lift(int x,int y){return x+41*((x^y)&1);}
inline Candidate unpack(int id,Bits mask){
    int f=id%2; id/=2;
    int e=id%2; id/=2;
    int p=id%3+1; id/=3;
    int d=id%41; id/=41;
    int c=id%41; id/=41;
    return {lift(id!=41,p/2),lift(id==41?1:id,p%2),lift(c,e),lift(d,f),mask,elems(mask)};
}
inline int inv(int a,int m){
    for(int i=1;i<m;i++) if((i*a%m+m)%m==1) return i;
    assert(false); return -1;
}

// Check the compressed index against the actual field residues, without
// sharing the unpacking formula for the final direction.
void check_indices(){
    vector<bool> seen(N);
    for(int id=0;id<N;id++){
        auto r=unpack(id,0);
        assert(gcd(gcd(r.a,r.b),82)==1);
        int a=r.a%41,b=r.b%41;
        assert(a==1 || (a==0 && b==1));
        int l=a==0?41:b;
        int small=(r.a%2)*8+(r.b%2)*4+(r.c%2)*2+r.d%2;
        int back=((l*41+r.c%41)*41+r.d%41)*12+small-4;
        assert(back==id && !seen[back]);
        seen[back]=true;
    }
}
void check_row(const Data& zs,const Candidate& r){
    Bits used=0;
    for(auto &z:zs){
        int u=0,v=0;
        for(int i=1;i<int(z.size());i+=2){
            used|=bit((r.a*z[i-1]+r.b*z[i]+r.c*u+r.d*v)%82);
            u=z[i-1]; v=z[i];
        }
    }
    assert((used^r.holes)==bit(82)-1);
}

// A. Each event supplies a 24-bit pattern, one output bit for each
// primitive binary projection (three current and four previous choices).
vector<Bits> scanA(const Data& zs) {
    struct Quad{int a,b,c,d;uint32_t pattern;};
    vector<Quad> bank;
    for(auto &z:zs){
        int c=0,d=0;
        for(int i=0;i+1<int(z.size());i+=2){
            int a=z[i],b=z[i+1];
            uint32_t pattern=0;
            for(int j=0;j<12;j++){
                int y=((1+j/4)/2)*a+((1+j/4)%2)*b+(j/2%2)*c+(j%2)*d;
                pattern|=1u<<(2*j+y%2);
            }
            bank.push_back({a,b,c,d,pattern});
            c=a; d=b;
        }
    }
    vector<Bits> out(N);
    int h=0;
    vector<int> first(bank.size()),base(bank.size());
    for(int a=0;a<42;a++){
        for(int i=0;i<int(bank.size());i++)
            first[i]=a==41?bank[i].b:bank[i].a+a*bank[i].b;
        for(int u=0;u<41;u++){
            for(int i=0;i<int(bank.size());i++) base[i]=first[i]+u*bank[i].c;
            for(int v=0;v<41;v++){
                uint32_t bits[41]={};
                for(int i=0;i<int(bank.size());i++)
                    bits[(base[i]+v*bank[i].d)%41]|=bank[i].pattern;
                for(int x=0;x<41;x++){
                    for(auto m=FULL^bits[x];m;m&=m-1){
                        int k=__builtin_ctz(m);
                        out[h+k/2]|=bit(lift(x,k%2));
                    }
                }
                h+=12;
            }
        }
    }
    assert(h==N);
    return out;
}

// B. Group occurrences in each field-41 bucket by the four input parities.
// A table of 2^16 masks then gives both output parities for each binary row.
vector<Bits> scanB(const Data& zs){
    static uint32_t table[65536];
    if(!table[1]){
        for(int m=1;m<65536;m++){
            int t=__builtin_ctz(m);
            uint32_t add=0;
            for(int k=4;k<=15;k++){
                int parity=__builtin_parity(t&k);
                add|=1u<<((k-4)*2+parity);
            }
            table[m]=table[m&(m-1)]|add;
        }
    }
    vector<int> p,q,r,s,flag;
    for(auto &z:zs) for(int i=1;i<int(z.size());i+=2){
        p.push_back(z[i-1]); q.push_back(z[i]);
        r.push_back(i==1?0:z[i-3]); s.push_back(i==1?0:z[i-2]);
        flag.push_back(1<<((p.back()%2)*8+(q.back()%2)*4+(r.back()%2)*2+s.back()%2));
    }
    int n=int(p.size());
    vector<int> right(41*n),left(n);
    for(int d=0;d<41;d++) for(int i=0;i<n;i++) right[d*n+i]=s[i]*d%41;
    vector<Bits> out(N);
    vector<bool> seen(N/12);
    for(int l=0;l<=41;l++){
        int k=(l==0||l==41)?1:inv(l,41);
        int line=l==41?0:(l==0?41:k);
        Bits pos[41][2];
        for(int x=0;x<82;x++) pos[(x*(l==0||l==41?1:l))%41][x%2]=bit(x);
        for(int c=0;c<41;c++){
            for(int i=0;i<n;i++)
                left[i]=((l==41?p[i]:l*p[i]+q[i])+c*r[i])%41;
            for(int d=0;d<41;d++){
                int index=(line*41+c*k%41)*41+d*k%41;
                assert(!seen[index]);
                seen[index]=true;
                uint16_t patterns[41]={};
                for(int i=0;i<n;i++)
                    patterns[(left[i]+right[d*n+i])%41]|=flag[i];
                for(int x=0;x<41;x++){
                    uint32_t m=FULL&~table[patterns[x]];
                    while(m){
                        int j=31-__builtin_clz(m);
                        out[index*12+j/2]|=pos[x][j%2];
                        m^=1u<<j;
                    }
                }
            }
        }
    }
    return out;
}

void witness(const Data& zs,const vector<Candidate>& bank,Lift w){
    // Construct two legal rows, count the union including odd endpoints,
    // undo them by the adjugate formula and compare every rank pair.
    Candidate x=bank[w.i],y=bank[w.j];
    int a=x.a*w.common%82,b=x.b*w.common%82;
    int c=y.a*w.common*w.relative%82,d=y.b*w.common*w.relative%82;
    int i=inv(a*d-b*c,82);
    Bits mask=0;
    for(auto &z:zs){
        int u=0,v=0;
        for(int t=0;t+1<int(z.size());t+=2){
            int f=(x.c*u+x.d*v)*w.common+w.offset;
            int g=((y.c*u+y.d*v)*w.relative+w.shift)*w.common+w.offset;
            int s=(a*z[t]+b*z[t+1]+f)%82;
            int r=(c*z[t]+d*z[t+1]+g)%82;
            mask|=bit(s)|bit(r);
            int h=(s-f)%82,j=(r-g)%82;
            u=(((d*h-b*j)*i)%82+82)%82;
            v=(((a*j-c*h)*i)%82+82)%82;
            assert(u==z[t] && v==z[t+1]);
        }
        if(z.size()%2) mask|=bit(z.back());
    }
    assert(weight(mask)==82-w.k);
}
int main(int argc,char**){
    if(argc>1){
        check_indices();
        int n;
        while(scanf("%d",&n)==1){
            vector<Candidate> bank;
            Bits singles=0;
            for(int i=-1;i<n;i++){
                int a,b,size;
                if(scanf("%d%d%d",&a,&b,&size)!=3) return 1;
                Bits m=0;
                for(int j=0;j<size;j++){
                    int x;
                    if(scanf("%d",&x)!=1) return 2;
                    m|=bit(x);
                }
                if(i<0) singles=m;
                else bank.push_back({a,b,0,0,m,elems(m)});
            }
            auto sol=relative(bank,singles,1);
            assert(sol.k==classes(bank,singles,1));
            printf("%d\n",sol.k);
        }
        return 0;
    }
    Data zs(9);
    Bits tail=0;
    for(auto &z:zs){
        int n;
        if(scanf("%d",&n)!=1) return 3;
        z.resize(n);
        for(auto &x:z) if(scanf("%d",&x)!=1 || x<0 || x>=82) return 4;
        if(n%2) tail|=bit(z.back());
    }
    clock_t start=clock();
    auto a=scanA(zs);
    clock_t mid=clock();
    auto b=scanB(zs);
    assert(a==b);
    clock_t end=clock();
    int hist[83]={},m=0;
    for(auto mask:a){ int k=weight(mask); hist[k]++; m=max(m,k); }
    clock_t ta=0,tb=0;
    int answer=-1;
    for(int minsize=min(m,3);minsize>=1;minsize--){
        vector<Candidate> bank;
        for(int id=0;id<N;id++) if(weight(a[id])>=minsize) bank.push_back(unpack(id,a[id]));
        for(auto &row:bank) check_row(zs,row);
        clock_t t=clock();
        auto sol=relative(bank,tail,minsize);
        clock_t t2=clock();
        answer=classes(bank,tail,minsize);
        assert(answer==sol.k);
        ta+=t2-t; tb+=clock()-t2;
        if(answer>0){witness(zs,bank,sol);break;}
    }
    assert(answer>0);
    printf("%d %.8f %.8f",82-answer,double(mid-start+ta)/CLOCKS_PER_SEC,double(end-mid+tb)/CLOCKS_PER_SEC);
    for(int i=0;i<=m;i++) printf(" %d",hist[i]);
    puts("");
}
