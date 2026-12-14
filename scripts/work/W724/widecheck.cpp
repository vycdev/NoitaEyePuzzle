#include "wideback.hpp"
struct Cut{
    int a,b,cuts;
    List proof;
};
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    ifstream proof("generated/work_W724/wide.log"),menu("generated/work_W724/widemenu.log");
    int n=0,proven=0,unknown=0,leaves=0;
    string key;
    while(seconds()<deadline && proof>>key && key=="block"){
        int d,step,lo,id,length;
        double elapsed;
        proof>>d>>step>>lo>>id>>length>>elapsed;
        int dr,s,l,h,count;
        menu>>dr>>s>>l>>h>>count;
        assert(menu && dr==d && step==s && l==lo && id==h && count==length);
        List roots(count);
        for(auto& t:roots) menu>>t;
        auto& m=d==1?fw:bw;
        auto bank=Setting{d,step,lo,id,{}}.bank(step==2?41:step==41?2:39);
        Tree tree(m,id,wires);
        assert(back(tree,bank) && tree.roots()==roots);
        int k=0,passed=0,miss=0;
        while(k<count && seconds()<deadline){
            Cut item;
            if(!(proof>>item.a>>item.b>>item.cuts)) break;
            assert(item.a<=item.b);
            for(int t=item.a;t<=item.b;t++) assert(roots.at(k++)==t);
            int size=item.b-item.a+1;
            if(item.cuts<0){miss+=size;continue;}
            item.proof.resize(4*item.cuts+2);
            for(auto& value:item.proof) proof>>value;
            assert(proof);
            Proof reach(tree,item.a,item.b);
            bool simple=false;
            for(int r=1;r<=82;r++){
                U choices=fill83;
                for(auto& x:reach.forced[r]) choices&=x.counts;
                if(!choices) simple=true;
            }
            if(simple){passed+=size;continue;}
            size_t pos=0;
            function<void(Times&)> check=[&](Times& times){
                int v=item.proof.at(pos++),t=item.proof.at(pos++);
                if(v){
                    Times right=times;
                    auto& node=times.at(v);
                    for(int j=0;j<int(node.bits.size());j++){
                        int off=t-(j+node.lo)*82;
                        U mask=off<0?0:off>=81?fill82:(U(2)<<off)-1;
                        node.bits[j]&=mask;
                        right[v].bits[j]&=~mask;
                    }
                    check(times);check(right);
                }else{
                    Allowed d;d.fill(fill83);
                    int fail=0;
                    while(!fail){
                        auto prev=d;
                        if(!narrow(tree,bank,d,times,fail,0,fill83,true) || d==prev) break;
                    }
                    assert(fail);
                    leaves++;
                }
            };
            check(reach.arrival);
            assert(pos==item.proof.size());
            passed+=size;
        }
        cout<<n<<' '<<count<<' '<<passed<<' '<<miss<<' '<<seconds()<<endl;
        proven+=passed;unknown+=miss;n++;
        if(k<count) break;
    }
    cout<<"cpu "<<seconds()<<" live "<<n<<" proven "<<proven<<" capped "<<unknown<<" leaves "<<leaves<<endl;
}
