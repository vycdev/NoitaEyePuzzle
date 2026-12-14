#define main propagate_main
#include "propagate.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    ifstream f("generated/work_W724/slack.log");
    string key,tail; int id=-1,target=-1,bad=-1,good=-1;
    while(f>>key){
        if(key=="boundary") f>>id>>target>>bad>>good;
        getline(f,tail);
    }
    assert(good==bad+1 && bad>=0);
    int joined=0,split=0;
    for(int i=0;i<int(list.size());i++){
        auto& s=list.at(i);
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        Tree tree(m,s.id,wires);
        tree.back(bank);
        assert(tree.roots()==s.times);
        auto reject=[&](int l,int h,int K){
            Proof p(tree,l,h);
            Allowed d;d.fill((U(2)<<(82-K))-1);
            // Without conditional propagation, try only the forced visits.
            for(int r=1;r<=82;r++){
                for(auto& x:p.forced[r]){
                    U pre=x.counts;
                    for(int j=1;j<=K;j++) pre|=x.counts>>j;
                    d[r]&=pre;
                }
                if(!d[r]) return true;
            }
            int failed=0;
            while(!failed){
                auto prev=d;
                if(!narrow(tree,bank,d,p.arrival,failed,K) || d==prev) break;
            }
            return bool(failed);
        };
        if(i==id) assert(!reject(target,target,good));
        for(size_t a=0,b;a<s.times.size();a=b){
            if(seconds()>deadline) return 2;
            for(b=a+1;b<s.times.size() && s.times[b]==s.times[b-1]+1;b++){}
            int l=s.times[a],h=s.times[b-1];
            if(reject(l,h,bad)) joined+=h-l+1;
            else for(int t=l;t<=h;t++){
                assert(reject(t,t,bad));
                split++;
            }
        }
        cout<<"checked "<<i<<' '<<joined<<' '<<split<<' '<<seconds()<<endl;
    }
    assert(joined+split==95382);
    cout<<"cpu "<<seconds()<<" checks "<<auditCount<<endl;
}
