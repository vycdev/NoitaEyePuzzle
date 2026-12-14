#define W675_LIBRARY
#include "walk.cpp"
#include <bitset>

struct Top {
    Deck rows[83],dest[83]; // tail and inverse composed movement
    int move,offset;
    bool scatter;
    int index(int r)const{return offset<0?0:r-1+offset;}
    int initialSite(int r,int j)const{
        if(!j)return r;
        if(!move)return j==r?0:j;
        if(move==1)return j<=r?j-1:j;
        return (j+r)%83;
    }
    void prepare(){
        for(int r=1;r<83;r++){
            Deck q=rows[index(r)];
            assert(q[0]==0);
            for(int j=0;j<83;++j){
                int was=initialSite(r,scatter?j:q[j]);
                int now=scatter?q[j]:j;
                dest[r][was]=now;
            }
            assert(dest[r][r]==0);
        }
    }
    void step(Deck &d,int r)const{
        if(!move)swap(d[0],d[r]);
        if(move==1)rotate(d.begin(),d.begin()+r,d.begin()+r+1);
        if(move==2)rotate(d.begin(),d.begin()+r,d.end());
        auto &q=rows[index(r)];
        Deck old=d;
        if(scatter)for(int j=1;j<83;j++)d[q[j]]=old[j];
        else for(int j=1;j<83;j++)d[j]=old[q[j]];
    }
    Word encode(Deck d,const Word &plain)const{
        Word ans;
        for(int r:plain){
            auto v=d[r];
            step(d,r);
            assert(v==d[0]);ans.push_back(v);
        }
        return ans;
    }
};
struct Tally {
    int length=0,en=0,fi=0,wide=0,top=0,distinct=0;
    U check=0;
};
Tally trace(const Top &t,const Msg &m,bool physical){
    Deck d=physical?m.initial:m.pos;
    Tally o;
    bitset<83> used;
    for(int c:m.ct){
        int r=physical?find(d.begin(),d.end(),c)-d.begin():d[c];
        o.check=o.check*83+r;
        if(!r){o.top=1;break;}
        if(!used[r]){
            if(o.distinct==30){o.wide=1;break;}
            used.set(r);o.distinct++;
        }
        if(o.en==o.length&&r<=27)o.en++;
        if(o.fi==o.length&&r<=30)o.fi++;
        o.length++;
        if(physical)t.step(d,r);
        else for(int j=0;j<83;++j)d[j]=t.dest[r][d[j]];
    }
    return o;
}
struct Report {
    U trials=0,settings=0,top=0,wide=0,pass27=0,pass30=0,lit27=0,lit30=0,check=0,steps=0;
    int max27=0,max30=0,best=-1,which=0;
    string tag;
    void add(Tally o,int len,const string &id,int i){
        trials++;
        settings+=(i%9==8);
        top+=o.top;wide+=o.wide;
        lit27+=o.en==len;lit30+=o.fi==len;
        pass30+=o.length==len;pass27+=o.length==len&&o.distinct<=27;
        max27=max(max27,o.en);max30=max(max30,o.fi);
        steps+=o.length;
        check=check*1000003+o.check;
        if(best<o.length){best=o.length;which=i;tag=id;}
    }
    void print(string group){
        cout<<group;
        for(auto v:{settings,trials,top,wide,pass27,pass30,lit27,lit30,steps,check})cout<<" "<<v;
        cout<<" "<<max27<<" "<<max30<<" "<<best<<" "<<tag<<" "<<which<<"\n";
    }
};
void controls(const Top &t,const Deck &D){
    for(int count:{27,30,31,82}){
        Word pt;
        for(int j=0;j<98;j++)pt.push_back(count==82?82:1+(j%count));
        Msg m(D,t.encode(D,pt));
        for(bool phys:{false,true}){
            Tally z=trace(t,m,phys);
            assert(!z.top);
            if(count==82)assert(z.distinct==1&&z.en==0&&z.fi==0&&z.length==98);
            else{
                assert(z.distinct==min(count,30)&&z.length==(count==31?30:98));
                assert(z.en==(count==27?98:27)&&z.fi==(count==31?30:98));
            }
        }
        m.ct[1]=m.ct[0];
        for(bool phys:{false,true}){
            auto z=trace(t,m,phys);assert(z.top&&z.length==1);
        }
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    auto start=chrono::steady_clock::now();
    bool phys=string(argv[2])=="physical";
    ifstream in(argv[1]);
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return Card(x);};
    Deck I,D;
    iota(I.begin(),I.end(),0);
    for(auto &c:D)c=card();
    vector<Word> obs;
    for(int i=0;i<9;++i){
        int n;in>>n; Word ct(n);for(auto &c:ct)c=card();
        assert(ct.front()==D[74+i]);
        obs.push_back(ct);
    }
    vector<Msg> messages;
    for(auto base:{D,I})for(int rev:{0,1})for(int cut=0;cut<83;cut++){
        Deck src=base;
        if(phys){
            if(rev)reverse(src.begin(),src.end());
            rotate(src.begin(),src.begin()+cut,src.end());
        }else for(int i=0;i<83;i++){
            int p=(i+cut)%83;src[i]=base[rev?82-p:p];
        }
        for(int f:{0,1,2,3})for(auto ct:obs){
            auto d=src;
            auto p=find(d.begin(),d.end(),ct[0]);
            if(f==2)iter_swap(p,d.begin());
            if(f==3)rotate(d.begin(),p,d.end());
            if(f!=1)ct.erase(ct.begin());
            messages.emplace_back(d,ct);
        }
    }
    string schedule;
    int mode,n,empty,banks=0;
    Top t;
    map<string,Report> stats;
    string moves[]={"swap","front","cut"};
    string offsets[]={"common","rank0","rank1"};
    while(in>>schedule>>mode>>n>>empty){
        assert(mode==0&&n==83&&!empty);
        for(auto &q:t.rows){
            for(auto &v:q)v=card();
            Deck z=q;sort(z.begin(),z.end());assert(z==I);
        }
        for(int move=0;move<3;++move)for(int choice=-1;choice<=1;++choice)for(int inv:{0,1}){
            t.move=move;t.offset=choice;t.scatter=inv;
            t.prepare(); controls(t,D); banks++;
            string group=moves[move]+"_"+offsets[choice+1]+(inv?"_scatter":"_gather");
            string id=schedule+"_"+group;
            auto &full=stats[group];
            auto &base=stats["subset_uncut"];
            for(int i=0;i<(int)messages.size();++i){
                auto &m=messages[i];auto v=trace(t,m,phys);
                full.add(v,m.ct.size(),id,i);
                if((i/36)%166==0)base.add(v,m.ct.size(),id,i);
                if(v.fi==(int)m.ct.size()){
                    Deck d=m.initial;Word path;
                    for(auto c:m.ct){
                        int a=find(d.begin(),d.end(),c)-d.begin();
                        path.push_back(a);t.step(d,a);
                    }
                    assert(t.encode(m.initial,path)==m.ct);
                    cerr<<"FULL "<<id<<" "<<i<<" ";
                    for(int a:path)cerr<<a<<",";
                    cerr<<"\n";return 3;
                }
            }
        }
    }
    assert(in.eof()&&banks==306);
    cout<<"group settings trials top too_wide pass27 pass30 literal27 literal30 valid_steps checksum max27 max30 best tag index\n";
    for(auto &p:stats)p.second.print(p.first);
    cerr<<"banks "<<banks<<" plants "<<4*banks<<" bad "<<4*banks<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
