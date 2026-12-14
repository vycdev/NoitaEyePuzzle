// Meet at an arbitrary book boundary. An alignment only constrains the
// letters at diagonal positions. No labels are assigned to holes.
#include "masks.cpp"
using Word=uint64_t;
struct Map {
    int width=0;
    Set target[34]={};
};
struct Bank {
    vector<Map> align[3];
    void generate(Map m,int t,int g,int total){
        if(!g){
            while(t<32) m.target[m.width++]=one(t++);
            align[total].push_back(m);
            return;
        }
        for(;;){
            Map del=m;
            del.width++;
            generate(del,t,g-1,total);
            if(t==32) break;
            generate(m,t+1,g-1,total);
            m.target[m.width++]=one(t++);
        }
    }
    Bank(){for(int i=0;i<3;i++) generate(Map(),0,i,i);}
};
struct Projection {
    unordered_set<Set> allowed;
    Hits scorer;
    vector<vector<Word>> reject;
    int words;
    const Bank& bank;
    Projection(const Set* masks,int n,const Bank& laws):scorer(masks,n),reject(34*34*34),bank(laws){
        // A matched subset may omit *any* of a legal letter's visits.
        for(int i=0;i<n;i++){
            Set s=masks[i];
            while(s){allowed.insert(s);s=(s-1)&masks[i];}
        }
        allowed.insert(0);
        const auto& maps=bank.align[2];
        words=(maps.size()+63)/64;
        assert(words<=40);
        for(int i=0;i<32;i++) for(int j=i+1;j<33;j++) for(int k=j+1;k<34;k++){
            auto& v=reject[(i*34+j)*34+k];
            v.resize(words);
            for(size_t p=0;p<maps.size();p++){
                const auto& m=maps[p].target;
                if(!allowed.count(m[i]|m[j]|m[k])) v[p/64]|=one(p%64);
            }
        }
    }
    int cheap(const B *src,int n,int bound)const{
        int freq[30]={},index[30][34],active[30],r=0;
        for(int i=0;i<min(n,34);i++){
            int c=src[i];
            index[c][freq[c]++]=i;
            if(freq[c]==2) active[r++]=c;
        }
        auto loss=[&](const Map& layout,int max_loss){
            if(layout.width>n) return 99;
            int value=0;
            for(int j=0;j<r;j++){
                int c=active[j];
                Set v=0;
                for(int l=0;l<freq[c];l++) v|=layout.target[index[c][l]];
                if(size_of(v)>1 && !allowed.count(v)){
                    if(value==max_loss) return 99;
                    value+=scorer.loss(v);
                    if(value>max_loss) return 99;
                }
            }
            return value;
        };
        int best=min(bound+1,loss(bank.align[0][0],bound));
        if(best<2 || !bound) return best;
        for(auto& m:bank.align[1]){
            best=min(best,1+loss(m,best-2));
            if(best==1) return best;
        }
        if(best<3 || bound<2) return best;
        // Two gaps leave no substitutions. A single impossible triple suffices.
        Word bits[40];
        fill(bits,bits+words,~Word(0));
        auto& variants=bank.align[2];
        if(variants.size()%64) bits[words-1]=one(variants.size()%64)-1;
        for(int i=0;i<r;i++){
            int c=active[i];
            const int* q=index[c];
            for(int l=2;l<freq[c];l++){
                auto& row=reject[(q[l-2]*34+q[l-1])*34+q[l]];
                Word live=0;
                for(int j=0;j<words;j++) live|=(bits[j]&=~row[j]);
                if(!live) return best;
            }
        }
        for(int j=0;j<words;j++) while(bits[j])
            if(!loss(variants[64*j+take(bits[j])],0)) return 2;
        return best;
    }
    // Test above the cheap cut on the opposite side only. A partial set of
    // diagonal positions cannot cost more than a superset.
    bool visit(const B* src,int n,int t,int gap,int sub,Set *by)const{
        if(t==32) return n>=gap; // any remaining gaps must delete trailing input
        if(32-t>n+gap) return false;
        if(n){
            int c=*src;
            Set old=by[c],now=old|one(t);
            int extra=0;
            if(old && !allowed.count(now)){
                if(sub || !allowed.count(old)) extra=scorer.loss(now)-scorer.loss(old);
                else extra=1;
            }
            if(extra<=sub){
                by[c]=now;
                bool ok=visit(src+1,n-1,t+1,gap,sub-extra,by);
                by[c]=old;
                if(ok) return true;
            }
        }
        return gap>0 && (visit(src,n,t+1,gap-1,sub,by)
                          || (n && visit(src+1,n-1,t,gap-1,sub,by)));
    }
    int threshold(const B *src,int n,int low,int high)const{
        Set by[30]={};
        for(int budget=low;budget<=high;budget++)
            for(int gap=0;gap<=budget;gap++)
                if(visit(src,n,0,gap,budget-gap,by)) return budget;
        return high+1;
    }
};
extern "C" int cheap_all(const Set* masks,int nm,const B* text,int n,int bound,B* out){
    Bank bank;
    Projection p(masks,nm,bank);
    for(int i=0;i<=n;i++) out[i]=p.cheap(text+i,n-i,bound);
    return bank.align[2].size();
}
extern "C" void opposite(const Set* masks,int nm,const B* text,int n,int cut,int limit,B* cost,
                         const B* other,int64_t* stats){
    Bank bank;
    Projection p(masks,nm,bank);
    for(int i=0;i<=n;i++){
        int b=other[n-i];
        if(b>cut || cost[i]<=cut || b+cut+1>limit) continue;
        ++stats[b];
        cost[i]=p.threshold(text+i,n-i,cut+1,limit-b);
    }
}
extern "C" void recursive_test(const Set* masks,int nm,const B* text,int n,int cut,B* out){
    Bank bank;
    Projection p(masks,nm,bank);
    for(int i=0;i<=n;i++) out[i]=p.threshold(text+i,n-i,0,cut);
}
