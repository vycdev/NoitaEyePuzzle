#include "closure.hpp"
int main(){
    auto start=Clock::now();
    load();tests();
    ofstream out("results/work/W639/closure.tsv");
    out<<"subset direction L distinct lower incompatible_ranks\n";
    bool triple=false;
    for(int n=1;n<=(triple?3:2);n++){
        for(int mask=1;mask<512;mask++)if(__builtin_popcount(mask)==n){
            vector<V> rows;
            for(int i=0;i<9;i++)if(mask>>i&1)rows.push_back(panel[i]);
            Pairing f(rows);
            for(int d=0;d<2;d++){
                Bound b(rows,f,d);
                for(int L:{20,26,28,29}){
                    M witness=b.lower(L);
                    if(n==2 && sizeOf(witness)<=L)triple=true;
                    out<<mask<<" "<<arms[d]<<" "<<L<<" "<<sizeOf(f.all)<<" "<<sizeOf(witness)<<" ";
                    for(M q=witness;q;q&=q-1)out<<pick(q)<<((q&(q-1))?",":"");
                    out<<"\n";
                }
            }
        }
        cerr<<n<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds cumulative\n";
    }
}
