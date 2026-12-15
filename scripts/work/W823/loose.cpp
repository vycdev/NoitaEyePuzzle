#define W823_LIB
#include "decision.cpp"
// Independently precompute every two-visit obstruction, then walk
// the unmarked/marked branches at every occurrence. Equality only.
struct Loose{
    Observation z;
    int use[30],base,best;
    bool possible[64][64]{};
    I nodes=0;
    Timer timer;
    Loose(const Stream &q,const Cell &cell,int side):z(q,cell.orient,cell.y[side]),base(cell.levels[side][0]),timer{150}{
        fill(use,use+30,-1);
        for(int i=0;i<64;i++)for(int j=i+1;j<64;j++)
            for(int a=0;a<=i;a++)for(int b=a;b<=a+j-i;b++)
                if(z.x[i][a]==z.x[j][b])possible[i][j]=true;
    }
    void go(const U *w,int t,int count){
        if((++nodes&1048575)==0)timer.check();
        best=max(best,t);
        if(t==64)return;
        int c=w[t],old=use[c],x=z.x[t][count];
        if(old>=0&&old!=x)return;
        use[c]=x;
        go(w,t+1,count);go(w,t+1,count+1);
        use[c]=old;
    }
    void test(const Book &b){
        int pairs=0,hits=0,maxlen=0;
        for(int i:b.starts){
            Bits seen[30]={};bool ok=true;
            const U *w=&b.book[i];
            for(int t=0;t<base&&ok;t++){
                for(Bits work=seen[w[t]];work;work&=work-1)
                    if(!possible[__builtin_ctzll(work)][t]){ok=false;break;}
                seen[w[t]]|=bit(t);
            }
            if(!ok)continue;
            pairs++;best=0;
            go(w,0,0);
            if(best>=base){
                hits++;
                maxlen=max(maxlen,best);
            }
        }
        cout<<' '<<pairs<<' '<<hits<<' '<<maxlen<<' '<<nodes;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    map<int,Stream> streams;
    int n,nc,same;
    while(cin>>n>>nc>>same){
        assert(same && n==64);
        Book b;b.read(n,false);
        for(int i=0;i<nc;i++){
            Cell c;c.read(n);
            streams.try_emplace(c.stop,true,c.stop,n);
            cout<<c.tag;
            for(int p:{0,1}){
                Loose task(streams.at(c.stop),c,p);
                task.test(b);
            }
            cout<<' '<<seconds()<<endl;
        }
    }
    assert(cin.eof());
}
