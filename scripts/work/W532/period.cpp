#include "common.hpp"
Data d;
#include "masks.hpp"
// Separate construction. Group by letter and sign, count equal-pair
// incidence X+Y-2XY in each lag bin, sum by residue-zero lags.
Mask check(const B* x,const B* y,int n,const Book& k,char t){
    B pos[40][136],size[40]={},wire[83][136],cnt[83]={};
    int q[136],h=0,err[136]={};
    for(int i=n-1;i>=0;--i){
        h+=k.step(x[i],t);
        q[i]=h;
        pos[x[i]][size[x[i]]++]=i;
        wire[y[i]][cnt[y[i]]++]=i;
    }
    for(int c=0;c<k.size;++c)for(int j=1;j<size[c];++j){
        int u=pos[c][j];
        for(int i=0;i<j;++i){
            int v=pos[c][i];
            err[q[u]-q[v]]+=1-2*(y[u]==y[v]);
        }
    }
    for(int g=0;g<83;++g)for(int j=1;j<cnt[g];++j)
        for(int i=0;i<j;++i)++err[q[wire[g][j]]-q[wire[g][i]]];
    if(err[0])return 0;
    Mask result=0;
    for(int m=10;m<=135;++m){
        int total=0;
        for(int lag=m;lag<n;lag+=m)total+=err[lag];
        assert(total>=0);
        if(!total)result|=Mask(1)<<(m-10);
    }
    return result;
}
bool direct(const B* x,const B* y,int n,const Book& k,char t,int m){
    int q[136],h=0;
    for(int i=0;i<n;++i){
        q[i]=h%m;
        for(int j=0;j<i;++j)
            if(q[i]==q[j]&&(x[i]==x[j])!=(y[i]==y[j]))return false;
        h+=k.step(x[i],t);
    }
    return true;
}
void tests(){
    for(int i=0;i<136;++i)for(int m=10;m<=135;++m)
        if(i%m==0)forbidden[i]|=Mask(1)<<(m-10);
    ifstream f(dir+"plants");
    string lang;
    char t;
    int m,n,j,i,num=0;
    while(f>>lang>>t>>m>>n>>j>>i){
        auto& k=d.books[lang=="FI"];
        Wire x,y;
        Data::read(f,x.data(),n); Data::read(f,y.data(),n);
        int p[137]={};
        for(int a=0;a<n;++a)p[a+1]=p[a]+k.step(x[a],t);
        auto mask=allowed(x.data(),y.data(),p,n);
        assert(mask==check(x.data(),y.data(),n,k,t));
        for(int u=10;u<=135;++u)
            assert(bool(mask>>(u-10)&1)==direct(x.data(),y.data(),n,k,t,u));
        ++num;
    }
    assert(num==144);
    Census toy;
    Pair sel[9];
    int seq[9]={0,1,2,3,4,5,6,7,8};
    for(int b=0;b<9;++b)toy[b].add(1,0);
    assert(!disjoint(toy,seq,sel));
    for(int b=1;b<9;++b)toy[b].add(1,136*b);
    assert(disjoint(toy,seq,sel));
    for(int b=0;b<9;++b)for(int r=2;r<=20;++r)toy[b].add(r,0);
    assert(disjoint(toy,seq,sel));
}
int main(){
    elapsed();
    tests();
    ofstream output(out+"period.csv");
    output<<"lang,t,m,covered,disjoint";
    for(int b=0;b<9;++b)output<<",hits"<<b<<",runo"<<b<<",start"<<b;
    output<<"\n";
    for(auto& k:d.books)for(char t:string("VCA")){
        Census stats[126];
        for(int b=0;b<9;++b){
            auto y=d.wire[0][b].data();
            int n=d.len[b];
            for(int r=0;r<50;++r){
                auto& z=k.runs[r];
                vector<int> p(z.size()+1);
                for(int j=0;j<int(z.size());++j)p[j+1]=p[j]+k.step(z[j],t);
                for(int s=0;s+n<=int(z.size());++s){
                    auto x=z.data()+s;
                    Mask a=allowed(x,y,p.data()+s,n);
                    assert(a==check(x,y,n,k,t));
                    for(int offset:{0,64}){
                        uint64_t bits=a>>offset;
                        while(bits){
                            stats[offset+__builtin_ctzll(bits)][b].add(r+1,s);
                            bits&=bits-1;
                        }
                    }
                }
            }
            cout<<k.lang<<" "<<t<<" "<<b<<" "<<elapsed()<<endl;
        }
        for(int h=0;h<126;++h){
            auto& census=stats[h];
            int order[9],covered=0;
            Pair choice[9]={};
            iota(order,order+9,0);
            for(auto& cell:census)covered+=cell.count>0;
            stable_sort(order,order+9,[&](int a,int b){return census[a].points.size()<census[b].points.size();});
            bool joint=covered==9&&disjoint(census,order,choice);
            output<<k.lang<<","<<t<<","<<h+10<<","<<covered<<","<<joint;
            for(int b=0;b<9;++b){
                output<<","<<census[b].count;
                auto [r,s]=choice[b];
                if(joint){
                    assert(direct(k.runs[r-1].data()+s,d.wire[0][b].data(),d.len[b],k,t,h+10));
                    output<<","<<r<<","<<s;
                }else output<<",,";
            }
            output<<endl;
        }
    }
}
