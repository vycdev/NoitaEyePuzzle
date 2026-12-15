// Short even-minus-odd repeat statistic, common draws across side sizes.
#define W796_LIBRARY
#include "screen.cpp"
using Body = vector<u8>;
using Nine = array<Body,9>;
constexpr int L[9]={98,102,117,101,136,123,118,119,113};

struct Bank {
    Perm read{}, a{}, b{};
    // 83,83 denotes identity.
    void check(int A, const Perm& S){
        auto inv=inverse(S);
        for(int i=0;i<A;i++){
            int u=a[i],v=b[i];
            assert(read[i]<N && ((u==N && v==N)||(u<N && v<N && u!=v)));
            for(int j=0;j<A;j++){
                int r=read[j],s=r==u?v:r==v?u:r;
                if(i!=j) assert(r!=read[i]);
                assert(read[i]!=S[r] && read[i]!=S[s] && read[i]!=inv[s]);
            }
        }
    }
};
int compare(const Nine& out){
    int value=0;
    for(auto& row:out)
        for(size_t i=25;i+13<row.size();i++)
            for(int lag=2;lag<=12;lag+=2)
                value+=(row[i]==row[i+lag])-(row[i]==row[i+lag+1]);
    return value;
}
int by_label(const Nine& out){
    int total=0;
    for(auto& row:out){
        // Count repeated pairs by grouping the positions of each card.
        int last[N],prev[137]; fill_n(last,N,-1);
        for(int j=25;j<int(row.size());j++){
            int x=row[j];
            for(int i=last[x];i>=0 && j-i<=13;i=prev[i]){
                if(j-i>=2 && i+13<int(row.size())) total+=((j^i)&1)?-1:1;
            }
            prev[j]=last[x];
            last[x]=j;
        }
    }
    return total;
}
Nine emit(const Nine& text,int f,const Bank& k,const Perm& B,const Perm& S,const Perm& sign,
          bool check){
    Nine result;
    Perm inv=inverse(S),pos=inverse(B);
    for(int p=0;p<9;p++){
        Perm deck=B,loc=pos;
        auto& row=result[p];
        row.resize(L[p]+1);
        for(int t=f;t<=L[p];t++){
            int a=text[p][t],r=k.read[a];
            int x=row[t]=deck[r];
            assert(t==f || x!=row[t-1]);
            auto& m=sign[pos[x]]?S:inv;
            Perm next;
            for(int j=0;j<N;j++) next[j]=deck[m[j]];
            if(k.a[a]!=N) swap(next[k.a[a]],next[k.b[a]]);
            deck=next;
            if(check){
                assert(loc[x]==r);
                for(auto& y:loc){
                    y=sign[pos[x]]?inv[y]:S[y];
                    if(y==k.a[a]) y=k.b[a];
                    else if(y==k.b[a]) y=k.a[a];
                }
                for(int i=0;i<N;i++) assert(deck[loc[i]]==i);
            }
        }
    }
    return result;
}
int main(){
    Bases base; Triple moves;
    read_exact(base);read_exact(moves);
    u8 A;
    while(fread(&A,1,1,stdin)==1){
        assert(A==27 || A==30);
        u8 check;read_exact(check);
        Nine text;
        for(int i=0;i<9;i++){
            text[i].resize(L[i]+1);
            if(fread(&text[i][1],1,L[i],stdin)!=size_t(L[i])) abort();
        }
        Perm extra,relabel;
        read_exact(extra);read_exact(relabel);
        for(int q=0;q<2;q++) for(int j=0;j<4;j++){
            Bank k;
            read_exact(k.read);read_exact(k.a);read_exact(k.b);
            auto& S=j<3?moves[j]:extra;
            auto& B=base[j!=0];
            k.check(A,S);
            for(int f:{1,3}) for(int d=0;d<(j<3?4:42);d++){
                Perm sign;
                for(int i=0;i<N;i++) sign[i]=j<3?positive(i,d):i<d;
                auto rows=emit(text,f,k,B,S,sign,check);
                int stat=compare(rows);
                assert(stat==by_label(rows));
                if(check && j==3){
                    // Simultaneous slot relabelling and direction reversal.
                    Bank w=k;
                    Perm newS,newB,newSign;
                    for(int i=0;i<N;i++){
                        newS[relabel[S[i]]]=relabel[i];
                        newB[relabel[i]]=B[i];
                        newSign[relabel[i]]=!sign[i];
                    }
                    for(int a=0;a<A;a++){
                        w.read[a]=relabel[k.read[a]];
                        if(k.a[a]!=N){
                            w.a[a]=relabel[k.a[a]];
                            w.b[a]=relabel[k.b[a]];
                        }
                    }
                    w.check(A,newS);
                    assert(emit(text,f,w,newB,newS,newSign,false)==rows);
                }
                cout<<stat<<" ";
            }
        }
        cout<<endl;
    }
}
