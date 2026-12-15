#ifndef W796_LIBRARY
#define W796_LIBRARY
#include "screen.cpp"
#endif
using Body = vector<u8>;
using Nine = array<Body,9>;
constexpr int L[9]={98,102,117,101,136,123,118,119,113};

int spread(const Nine& out){
    int value=0,d[N]{};
    for(auto& row:out)
        for(size_t i=25;i+13<row.size();i++)
            for(int j=2;j<=13;j++) if(row[i]==row[i+j]) d[row[i]]+=j%2?-1:1;
    for(int n:d)value+=clamp(n,-2,2);
    // Enumerate all eligible pairs per glyph by following previous occurrences.
    int result=0;
    for(auto& row:out){
        int last[N],prev[137]; fill_n(last,N,-1);
        for(int j=25;j<int(row.size());j++){
            int x=row[j];
            for(int i=last[x];i>=0 && j-i<=13;i=prev[i]){
                if(j-i>=2 && i+13<int(row.size())) d[x]+=((j^i)&1)?1:-1;
            }
            prev[j]=last[x];
            last[x]=j;
        }
    }
    for(int x:d)result+=abs(x);
    assert(result==0);
    return value;
}
struct Key {
    Perm read,S,inv;
    Perm swaps[30],after[2][30];
    void load(int A){
        inv=inverse(S);
        for(int i=0;i<A;i++){
            read_exact(swaps[i]);
            for(int j=0;j<N;j++){
                int y=swaps[i][j];
                assert(y<N && swaps[i][y]==j);
                after[0][i][j]=inv[y];
                after[1][i][j]=S[y];
            }
            for(int j=0;j<A;j++){
                assert(read[i]!=S[read[j]]);
                for(int sign:{0,1})assert(after[sign][i][read[j]]!=read[i]);
            }
        }
    }
    Nine simulate(const Nine& text,int f,bool fixed,bool audit,bool even=false) const{
        Nine out;
        for(int p=0;p<9;p++){
            Perm deck=identity(),loc=deck;
            auto& row=out[p];row.resize(L[p]+1);
            for(int t=f;t<=L[p];t++){
                int a=text[p][t],r=read[a],x=row[t]=deck[r];
                assert(t==f || row[t-1]!=x);
                bool up=!fixed && (even?x%2==0:x<41);
                auto& move=after[up][a];
                Perm next;
                for(int j=0;j<N;j++) next[j]=deck[move[j]];
                deck=next;
                if(audit){
                    assert(loc[x]==r);
                    const auto& step=up?inv:S;
                    for(auto& y:loc) y=swaps[a][step[y]];
                    for(int i=0;i<N;i++)assert(deck[loc[i]]==i);
                }
            }
        }
        return out;
    }
};
#ifndef W796_EMBED
int main(){
    u8 A;
    while(fread(&A,1,1,stdin)==1){
        assert(A==27 || A==30);
        u8 check;read_exact(check);
        Nine text;
        for(int i=0;i<9;i++){
            text[i].resize(L[i]+1);
            if(fread(&text[i][1],1,L[i],stdin)!=size_t(L[i])) abort();
        }
        Key k;
        read_exact(k.S);read_exact(k.read);
        for(int q=0;q<2;q++) for(int n=0;n<4;n++){
            k.load(A);
            for(int f:{1,3}){
                cout<<spread(k.simulate(text,f,false,check))<<" ";
                if(check) cout<<spread(k.simulate(text,f,true,true))<<" ";
            }
        }
        cout<<endl;
    }
}
#endif
