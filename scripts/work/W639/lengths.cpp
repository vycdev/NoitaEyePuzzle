#include "pairing.hpp"
struct Pattern {
    M components[83],init=0,fin=0;
    int count=0,maxSize=0;
    bool distinct[2]={true,true};
    int p[83];
    int findRoot(int i){
        while(i!=p[i]){p[i]=p[p[i]];i=p[i];}return i;
    }
    Pattern(const V &y,const V &br,int s,const Pairing &f){
        iota(p,p+83,0);
        int n=y.size();
        for(int j=0;j<n;j++){
            if(br[s+j])init|=bit(y[j]);
            else if(j)p[findRoot(y[j])]=findRoot(y[j-1]);
            if(br[s+j+1])fin|=bit(y[j]);
        }
        M byRank[83]={};
        for(M q=f.all;q;q&=q-1){
            int i=pick(q);byRank[findRoot(i)]|=bit(i);
        }
        // Independent scan right to left, merging sets for overlapping words.
        for(int r=n;r>0;){
            M v=0;
            do{v|=bit(y[--r]);}while(r && !br[s+r]);
            for(int j=count-1;j>=0;j--)if(v&components[j]){
                v|=components[j];components[j]=components[--count];
            }
            components[count++]=v;
        }
        M remaining=f.all;
        for(int j=0;j<count;j++){
            M c=components[j];
            assert(c==byRank[findRoot(pick(c))] && (c&remaining)==c);
            remaining^=c;maxSize=max(maxSize,sizeOf(c));
            for(int a=0;a<2;a++){
                M edge=c&(a?fin:init);
                if(sizeOf(edge)>2 || (sizeOf(edge)==2 && !(edge&f.g[pick(edge)])))distinct[a]=false;
            }
        }
        assert(!remaining);
    }
    int needed(Pairing &f)const{
        int low=0;
        for(int j=0;j<count;j++){
            M c=components[j];
            if(sizeOf(c)>low)low=max(low,sizeOf(c)-f.checked(c));
        }
        return low;
    }
    int anchors(Pairing &f,int a)const{
        M edge=a?fin:init;
        return sizeOf(edge)-f.checked(edge);
    }
};
void tests(){
    mt19937 gen(63905);
    for(int rep=0;rep<600;rep++){
        int L=2+gen()%7,groups=rep%2?L:1+gen()%L,dir=(rep/2)%2;
        V y,br;
        map<int,int> chart;
        int last=-1,phase=0;
        for(int i=0;i<15;i++){
            V w(1+gen()%8);
            for(int &c:w)c=gen()%L;
            int bank=(dir?w.back():w.front())%groups;
            for(int j=0;j<int(w.size());j++){
                int x=w[j]+L*bank;phase=(x==last?1-phase:0);last=x;
                int v=chart.emplace(2*x+phase,chart.size()).first->second;
                y.push_back(v);br.push_back(!j);
            }
        }
        br.push_back(1);
        int start=gen()%5,cut=gen()%5;
        V crop(y.begin()+start,y.end()-cut);
        Pairing f(crop);Pattern u(crop,br,start,f);
        assert(u.needed(f)<=L && u.anchors(f,dir)<=L);
        if(groups==L)assert(u.distinct[dir]);
    }
}
int main(){
    auto start=Clock::now();
    load();tests();
    ofstream out("results/work/W639/lengths.tsv");
    out<<"lang panel windows pairCap minL runo offset at20 at26 at28 at29 literalI literalF edgeI edgeF\n";
    for(auto &book:books){
        for(int i=0;i<9;i++){
            auto &y=panel[i];Pairing f(y);
            int best=84,r0=-1,s0=-1,n=y.size(),cnt=0,passes[8]={};
            for(int r=0;r<50;r++){
                Run t(book.runs[r]);
                for(int s=0;s+n<=int(t.c.size());s++){
                    cnt++;Pattern u(y,t.br,s,f);
                    int crude=u.maxSize-f.total;
                    if(crude>=best && crude>29)continue;
                    int L=u.needed(f);assert(L>=crude);
                    if(L<best){best=L;r0=r+1;s0=s;}
                    if(L>29)continue;
                    passes[0]+=L<=20;passes[1]+=L<=26;passes[2]+=L<=28;passes[3]++;
                    for(int a=0;a<2;a++){
                        bool enough=u.anchors(f,a)<=29;
                        passes[4+a]+=enough && u.distinct[a];passes[6+a]+=enough;
                    }
                }
            }
            out<<book.lang<<" "<<names[i]<<" "<<cnt<<" "<<f.total<<" "<<best<<" "<<r0<<" "<<s0;
            for(int k:passes)out<<" "<<k;
            out<<endl;
            cerr<<book.lang<<" "<<names[i]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
        }
    }
}
