#define LOCAL_POOLS
#include "pool.cpp"

// A mismatch in a retained prefix can only be changed by removing a
// previously undecided glyph from inside that prefix.
struct Local:Search{
    Index &prefix;
    long long tested=0;
    Local(const Seq& y,vector<Index>& db,Index& p):Search({y},0,44,db),prefix(p){}
    void enumerate(int j,Mask prefixSet,Mask other){
        if(kept.size()==44){check(false);return;}
        assert(j<int(x.size()));
        int a=x[j];
        if(!(prefixSet&bit(a))){
            kept.push_back(a);
            int k=kept.size();
            if((k!=16 && k!=24 && k!=32) || prefix.count(pattern(kept,k,false)))
                enumerate(j+1,prefixSet,other|bit(a));
            kept.pop_back();
        }
        if(!(other&bit(a)))enumerate(j+1,prefixSet|bit(a),other|adj[a]);
    }
    void subsets(int next,Mask removed){
        kept.clear();
        int limit=0;
        Mask seen=0;
        for(int a:x){
            if(!(seen&bit(a))){seen|=bit(a);limit++;}
            if(removed&bit(a))continue;
            kept.push_back(a);
            int k=kept.size();
            if(k==44){check(true);break;}
            if((k==16 || k==24 || k==32) && !prefix.count(pattern(kept,k,true)))break;
        }
        for(int k=next;k<limit;k++){
            int a=order[k];
            if(!(banned&bit(a)) && !(adj[a]&removed))subsets(k+1,removed|bit(a));
        }
    }
};

int main(){
    for(int c=0;c<25;c++){
        Seq t=read(),good=read(),bad=read();
        for(bool first:{false,true}){
            vector<Index> test(1);
            Index p;
            test[0].insert(pattern(t,44,first));
            for(int k:{16,24,32})p.insert(pattern(t,k,first));
            for(auto &y:{good,bad}){
                Local z(y,test,p);
                if(first)z.subsets(0,0);else z.enumerate(0,0,z.banned);
                assert(bool(z.hits[0])==(y==good));
            }
        }
    }
    Packet ys;
    for(int i=0;i<9;i++)ys.push_back(read());
    for(bool first:{true,false}){
        vector<Index> db(4);
        Index prefix;
        for(int lang=0;lang<2;lang++)for(int r=0;r<50;r++){
            Seq s=read();
            for(int i=0;i+44<=int(s.size());i++)for(int mark:{0,1}){
                Seq t(s.begin()+i,s.begin()+i+44);
                if(mark){
                    if(first){
                        for(int j=1;j<44;j++)if(t[j-1]/4==t[j]/4)t[j]=0;
                    }else{
                        for(int j=0;j<43;j++)if(t[j]/4==t[j+1]/4)t[++j]=0;
                    }
                }
                auto p=pattern(t,44,first);
                db[2*lang+mark].insert(p);
                for(int k:{16,24,32})prefix.insert(p.substr(0,k));
            }
        }
        for(auto &m:db)cout<<m.size()<<" ";
        cout<<prefix.size()<<endl;
        for(auto &y:ys){
            Local z(y,db,prefix);
            if(first)z.subsets(0,0);else z.enumerate(0,0,z.banned);
            z.dump();
        }
    }
}
