// Follow a known inclusion path without exploring any alternate pools.
#define LIB734
#include "check.cpp"
int main() {
    ios::sync_with_stdio(false);
    int m,p,seed,off,k;
    while(cin>>m>>p>>seed>>off>>k) {
        Group g=0;
        for(int i=0;i<k;i++) {int x;cin>>x;g|=bit(x);}
        assert(pop(g)==k);
        Packet rows(m);
        for(auto& row:rows) {
            int length;cin>>length;
            row.resize(length);
            for(auto& x:row) cin>>x;
        }
        Group known=p<0?0:bit(p);
        Group all=bit(83)-1;
        Product prod;
        Languages run;
        int visits=0;
        while(true) {
            prod.project(rows,p,g&known,all^known);
            assert(prod.check() && run.test(rows,p,g&known,known));
            ++visits;
            if(known==all) break;
            int x=-1;
            pair<int,int> best{100000,100000};
            for(int i=0;i<m;i++) {
                int t=0;
                for(int y:rows[i]) {
                    if(!has(known,y)) {
                        pair<int,int> key{int(prod.events[i].size()),t};
                        if(key<best) best=key,x=y;
                        break;
                    }
                    t++;
                }
            }
            if(x<0) x=least(all^known);
            known|=bit(x);
        }
        Census c(rows,83,p,seed,4096);
        c.requireFree=true;
        c.test(g);
        if(k!=83) c.test(g^all);
        const auto& stat=c.counts[off];
        assert(!stat.caps && accumulate(stat.pass.begin(),stat.pass.end(),0L)==c.checks);
        cout<<visits<<" "<<stat.retries<<" "<<stat.most<<endl;
    }
}
