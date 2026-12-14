#define COVER
#include "binary.cpp"
namespace {
struct Degree:Paths{
    int k,lo;
    int by[2]={},failures=0;
    Degree(const Packet&p,int lower,int upper,int moves):Paths(p,upper),k(moves),lo(lower){}
    bool hits(Mask* row,int len,int allow){
        // Empty sets (forbidden self immediately repeated) handled outside.
        if(len<=allow)return true;
        if(!allow)return false;
        Mask first=row[0];
        for(int i=1;i<len;i++)if(countbits(row[i])<countbits(first))first=row[i];
        if(allow==1){
            for(int j=0;j<len;j++)first&=row[j];
            return first!=0;
        }
        Mask tail[1300];
        for(;first;first&=first-1){
            Mask z=bit(low(first));
            int left=0;
            for(int i=0;i<len;i++)if(!(z&row[i]))tail[left++]=row[i];
            if(hits(tail,left,allow-1))return true;
        }
        return false;
    }
    bool reference(Mask yes,Mask free,int y,int sign)const{
        // Rebuild using a running set of possible neighbors. Test the
        // transpose: can k columns cover every occurrence constraint?
        vector<Mask> sets;
        Mask since=0;
        int last=-1;
        for(int j=0;j<int(e.size());j++){
            int i=sign<0?j:int(e.size())-1-j;
            if(sign<0 ? e[i].start==i : i+1==int(e.size())||e[i+1].start==i+1){
                since=0;last=-1;
            }
            int z=e[i].y;
            if(z==y && last>=0 && (k==3||last!=y))sets.push_back(since&~bit(y));
            if(bit(z)&yes){last=z;since=bit(z);}
            if(bit(z)&free)since|=bit(z);
        }
        for(Mask u:sets)if(!u)return true;
        if(int(sets.size())<=k)return false;
        assert(sets.size()<128);
        Mask columns[N]={};
        for(int j=0;j<int(sets.size());j++)
            for(Mask u=sets[j];u;u&=u-1)columns[low(u)]|=bit(j);
        Mask all=bit(sets.size())-1;
        for(Mask u=sets.back();u;u&=u-1){
            Mask a=all&~columns[low(u)];
            if(!a)return false;
            for(Mask v=sets[low(a)];v;v&=v-1){
                Mask b=a&~columns[low(v)];
                if(!b)return false;
                if(k==3)for(Mask w=sets[low(b)];w;w&=w-1)if(!(b&~columns[low(w)]))return false;
            }
        }
        return true;
    }
    bool prune(Mask yes,Mask free){
        Mask row[1300];
        for(Mask u=yes;u;u&=u-1){
            int y=low(u);
            for(int sign:{-1,1}){
                int len=0;
                bool empty=false;
                for(int pos:times[y]){
                    Mask possible=0;
                    for(int i=pos+sign;i>=e[pos].start&&i<int(e.size())&&e[i].start==e[pos].start;i+=sign){
                        Mask z=bit(e[i].y);
                        if(yes&z){
                            if(e[i].y!=y)row[len++]=possible|z;
                            else if(k==3){row[len++]=possible;empty|=!possible;}
                            break;
                        }
                        possible|=free&z;
                    }
                    if(empty)break;
                }
                if(empty||!hits(row,len,k)){
                    assert(reference(yes,free,y,sign));
                    failures+=empty;
                    by[sign>0]++;
                    return true;
                }
            }
        }
        return false;
    }
    void visit(Mask yes,Mask free){
        if(charged>=5000000 || (!(charged&4095)&&double(clock())/CLOCKS_PER_SEC>=1798))throw runtime_error("cap");
        ++charged;
        int a=countbits(yes),f=countbits(free);
        if(a+f<lo)return;
        if(a==stop)free=0;
        if(a+f==lo){yes|=free;free=0;}
        if(prune(yes,free)){
            for(int j=max(0,lo-a);j<=min(f,stop-a);j++)volume+=choose[f][j];
            return;
        }
        if(!free){
            volume++;valid.push_back(yes);return;
        }
        int y=order[n-f];
        visit(yes|bit(y),free^bit(y));visit(yes,free^bit(y));
    }
};
}
int main(){
    Packet p;
    int k,lo,hi,nrows,queries;
    while(cin>>p.n>>k>>lo>>hi>>nrows>>queries){
        clock_t c=clock();
        p.rows.resize(nrows);
        for(auto& row:p.rows){
            int len;cin>>len;row.resize(len);
            for(int&y:row)cin>>y;
        }
        Degree d(p,lo,hi,k);
        for(int j=0;j<queries;j++){
            int m,y;cin>>m;
            Mask u=0;
            for(int i=0;i<m;i++){cin>>y;u|=bit(y);}
            Mask yes=0,free=bit(p.n)-1;
            for(int z:d.order){
                free^=bit(z);
                if(u&bit(z))yes|=bit(z);
                assert(!d.prune(yes,free));
            }
        }
        try{
            if(!queries){
                d.visit(0,bit(p.n)-1);
                Mask target=0;
                for(int j=lo;j<=hi;j++)target+=d.choose[p.n][j];
                assert(d.volume==target);
            }
            cout<<d.charged<<" "<<d.by[0]<<" "<<d.by[1]<<" "<<d.failures<<" "<<digits(d.volume)<<" "<<clock()-c;
            for(Mask u:d.valid)cout<<" "<<digits(u);
            cout<<endl;
        }catch(runtime_error&){cout<<"CAP "<<d.charged<<" "<<clock()-c<<endl;}
    }
}
