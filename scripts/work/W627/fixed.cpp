#define FIXED
#include "path.cpp"
int main(){
    auto start=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    string tag,d,f;
    int r,h;
    ofstream traces("results/work/W627/fixed.txt");
    ofstream prices("generated/work_W627/fixed_prices.txt");
    while(cin>>tag>>r>>h>>d>>f){
        Matrix wire(r);
        int total=0;
        for(auto &v:wire){int n;cin>>n;v.resize(n);total+=n;for(int &x:v)cin>>x;}
        if(r==1)continue;
        Panel model(wire);
        model.restrict_seeds();
        auto c=model.evaluate(false,0),p=model.evaluate(true,0);
        save(traces,tag,'C',c);save(traces,tag,'P',p);
        if(!h)assert((f=="C"?c:p).val<=0);
        if(!h || tag=="conflict")continue;
        int best=p.val,updates=0;
        int goal=total/10*U;
        Prices optimal=model.q;
        Dual certificate=p;
        for(int j=0;j<8000 && best<=goal && elapsed()<1800;j++){
            Prices before=model.q;
            int step=max(1,int(450*exp(-j/1300.0)));
            auto dual=model.evaluate(true,step);
            if(dual.val>best){
                best=dual.val;optimal=before;certificate=dual;
            }
            updates++;
        }
        model.q=optimal;
        assert(model.evaluate(true,0).val==best);
        if(best>p.val){
            save(traces,tag,'Q',certificate);
            prices<<tag<<"\n";
            for(auto &row:model.q)for(auto &cell:row){
                for(int x:cell)prices<<x<<" ";
                prices<<"\n";
            }
        }
        cerr<<tag<<" "<<total<<" "<<c.val<<" "<<p.val<<" "<<best<<" "<<updates<<" "<<elapsed()<<endl;
        traces.flush();prices.flush();
    }
    cerr<<"seconds "<<elapsed()<<endl;
}
