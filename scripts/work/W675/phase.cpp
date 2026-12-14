#define W675_NO_MAIN
#include "walk.cpp"

const U p=2147483647;
const int H=278659395;
Deck D,identity;
U states[20500],rowcheck=0;
int plants=0,resolved=0;
U jump(int k){
    U u=H,g=16807;
    while(k){
        if(k&1)u=u*g%p;
        g=g*g%p;k>>=1;
    }
    return u;
}
Deck perm(int off,int width){
    Deck x=identity;
    assert(off>=0&&off+81*width+1<20500);
    if(!replay){
        for(int i=82;i>0;--i){
            U v=states[off+1+width*(82-i)];
            int j=(i*v+p/2)/p;
            swap(x[j],x[i]);
        }
        return x;
    }
    Deck y;
    for(int i=1;i<=82;++i){
        U a=states[off+1+width*(82-i)]*i;
        int j=a/p+(2*(a%p)>p);
        swap(x[i],x[j]);
    }
    for(int i=0;i<83;++i)y[x[i]]=i;
    return y;
}
int code(int a,int n,bool lower){
    if(a==n-1)return 32;
    int nordic[3]={197,196,214};
    return (a<26?65+a:nordic[a-26])+(lower?32:0);
}
Deck prepare(const Deck &q,int kind){
    if(!kind)return q;
    Deck v;
    for(int i=0;i<83;i++){
        if(kind==1)v[q[i]]=i;
        if(kind==2)v[i]=D[q[i]];
        if(kind==3)v[i]=q[D[i]];
    }
    return v;
}
void trial(const Deck *rows,int n,string family,string desc,bool plant){
    string rule[]={"newtop","oldtop","old0","old1","new0","new1","held"};
    string action[]={"raw","inverse","Dq","qD"};
    Key k;
    k.n=n;
    for(int type=0;type<4;type++){
        for(int a=0;a<n;a++){
            k.q[a]=prepare(rows[a],type);
            for(auto v:k.q[a])rowcheck=rowcheck*263+v;
        }
        k.prep();
        for(int method=0;method<7;method++){
            if(method==6){
                for(int a=0;a<n;a++)swap(k.q[a][0],k.q[a][k.inv[a][a+1]]);
                k.prep();
            }
            Word r(n);
            if(method>=2&&method<=5)iota(r.begin(),r.end(),method%2);
            bool late=method==0||method>=4;
            if(plant){
                resolved+=controls(k,D,r,late,0);
                plants++;
            }
            string group=family+"_"+action[type]+"_"+rule[method];
            apply(k,stats[group],r,late,group+"_"+to_string(n)+"_"+desc,0,0);
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);
    replay=string(argv[2])=="physical";
    auto start=chrono::steady_clock::now();
    ifstream in(argv[1]);
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return Card(x);};
    for(auto &v:D)v=card();
    iota(identity.begin(),identity.end(),0);
    vector<Word> obs;
    for(int i=0;i<9;++i){
        int n;in>>n;
        Word ct(n);for(auto &v:ct)v=card();
        assert(ct.front()==D[74+i]);
        obs.push_back(ct);
    }
    for(auto base:{D,identity})for(int f=0;f<4;f++)for(auto ct:obs){
        Deck d=base;
        int j=find(d.begin(),d.end(),ct[0])-d.begin();
        if(f==2)swap(d[0],d[j]);
        if(f==3)for(int a=0;a<83;++a)d[a]=base[(a+j)%83];
        if(f!=1)ct.erase(ct.begin());
        packet.emplace_back(d,ct);
    }
    states[0]=H;
    for(int k=1;k<20500;k++)states[k]=replay?jump(k):states[k-1]*16807%p;
    vector<Deck> cache;
    for(int k=0;k<4850;k++)cache.push_back(perm(k,1));
    Deck rows[30];
    for(int n:{27,30}){
        for(int h=0;h<=82;h++){
            for(int b=1;b<=164;b++){
                for(int a=0;a<n;a++)rows[a]=cache.at(h+b*a);
                bool test=(h==0||h==82)&&(b==1||b==82||b==83||b==164);
                trial(rows,n,"step",to_string(h)+"_"+to_string(b),test);
            }
            for(int w:{n,83}){
                for(int a=0;a<n;a++)rows[a]=perm(h+a,w);
                trial(rows,n,"interleave",to_string(h)+"_"+to_string(w),h==0||h==82);
            }
        }
        for(int b:{1,82})for(int lower:{0,1}){
            for(int a=0;a<n;a++)rows[a]=perm(b*code(a,n,lower),1);
            trial(rows,n,"character",to_string(b)+"_"+to_string(lower),true);
        }
    }
    cout<<"group settings trials nodes ambiguous forks extra paths multiple caps best joint checksum tag zero zero trial_index histogram\n";
    for(auto &p:stats)p.second.report(p.first);
    cerr<<"plants "<<plants<<" resolved "<<resolved<<" rowcheck "<<rowcheck<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
