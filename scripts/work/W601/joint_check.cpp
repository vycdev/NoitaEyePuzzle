// Validate the joint prefilters on uncollapsed permutations and plants.
// Use the generic solver for every form even when the prefilter rejects.
#define W601_CHECK
#include "joint.cpp"
int main(){
    deadline=Clock::now()+chrono::seconds(1200);
    int id,positive;
    for(auto& y:panels)y.read();
    string s;
    while(cin>>id>>positive>>s){
        Panel toy;
        if(positive)toy.read();
        long long full=0,passed=0,all=0;
        for(auto& f:forms(s.substr(0,18),0)){
            Prefix q(f.t,f.pos);
            for(auto& u:forms(s.substr(18),18,f.t.back())){
                Ending z(0,u);
                V pos=f.pos;
                for(int v:u.pos)pos.push_back(v+f.pos.back()-17);
                string t=f.t+u.t;
                if(count_if(t.begin()+18,t.end(),[&](char c){return t.find(c)<18;})<4)continue;
                for(int p=0;p<(positive?1:9);p++){
                    auto& y=positive?toy:panels[p];
                    all++;
                    bool ok=false;
                    if(q.check(y)){
                        for(auto& kv:q.earliest){
                            auto& occ=y.occ[kv.first[2]];
                            if(occ.end()-upper_bound(occ.begin(),occ.end(),kv.second)<z.needR)continue;
                            if(z.possible(y,kv.first,kv.second)){ok=true;break;}
                        }
                    }
                    passed+=ok;
                    bool match=ok&&Exact(y,f,z.form).run(0);
                    Search solver(t,pos,y.x);
                    assert(solver.run(999,999)==match);
                    full+=match;
                }
            }
        }
        if(positive)assert(full);
        cout<<id<<" "<<all<<" "<<passed<<" "<<full<<"\n";
    }
}
