#define W796_EMBED
#include "mean.cpp"
#define L BODY_LENGTH
#include "spread.cpp"
#undef L
// Verify the quotient by sign complements and class-preserving renamings.
// Realize the actual opening at c1 and check all four transported rules.
void transport(const Nine& plain,const Nine& rows,const Key& k,int f,int b,const Perm& B){
    int x=b?54:66,z=b?68:5;
    assert(B[x]==66 && B[z]==5);
    for(int d=0;d<4;d++){
        bool invert=!positive(x,d);
        Perm pi;
        pi.fill(255);
        bool taken[N]{};
        if(f==1){
            pi[rows[0][1]]=x;
            pi[rows[0][2]]=z;
            taken[x]=true;
        }else pi[z]=z;
        taken[z]=true;
        for(int i=0;i<N;i++){
            if(pi[i]==255)for(int j=0;j<N;j++){
                if(taken[j] || (positive(j,d)^invert)!=(i%2==0))continue;
                pi[i]=j;taken[j]=true;break;
            }
            assert(pi[i]<N && (positive(pi[i],d)^invert)==(i%2==0));
        }
        Perm map,back;
        for(int i=0;i<N;i++)map[pi[i]]=pi[invert?k.inv[i]:k.S[i]];
        back=inverse(map);
        for(int p=0;p<9;p++){
            Perm deck=B;
            for(int t=f;t<=BODY_LENGTH[p];t++){
                int a=plain[p][t];
                int g=deck[pi[k.read[a]]];
                assert(g==B[pi[rows[p][t]]]);
                if(t==1)assert(g==66);
                if(t==2)assert(g==5);
                if(f==3 && t==3)assert(g!=5);
                auto& move=positive(pi[rows[p][t]],d)?map:back;
                Perm next;
                for(int i=0;i<N;i++)next[pi[i]]=deck[move[pi[k.swaps[a][i]]]];
                deck=next;
            }
        }
    }
}
int main(){
    Bases base;
    read_exact(base);
    int delta[N];
    for(int i=0;i<N;i++)delta[i]=1-2*(i&1);
    u8 A;
    while(fread(&A,1,1,stdin)==1){
        assert(A==27 || A==30);
        u8 check;read_exact(check);
        Nine text;
        Block r;
        for(int i=0;i<9;i++){
            text[i].resize(BODY_LENGTH[i]+1);
            if(fread(&text[i][1],1,BODY_LENGTH[i],stdin)!=size_t(BODY_LENGTH[i]))abort();
            r[i].fill(255);
            copy(text[i].begin(),text[i].end(),r[i].begin());
        }
        // Equality of printed prefixes is equivalent to equality of text
        // prefixes by common reset and injective reading. Reuse this tree.
        Marginal m(r);
        assert(m.den[0]==417695 && m.den[1]==415862 && m.den[2]==164125);
        Key k;
        read_exact(k.S);read_exact(k.read);
        for(int q=0;q<2;q++)for(int n=0;n<4;n++){
            k.load(A);
            for(int f:{1,3}){
                Nine rows=k.simulate(text,f,false,check,true);
                int accept=0;
                if(f==1){
                    if(rows[0][1]%2==0)accept=(rows[0][2]&1)?1:2;
                }else{
                    accept=3;
                    for(auto& row:rows){
                        if(row[3]==5)accept&=2;
                        if(row[3]==68)accept&=1;
                    }
                    // Constant dummy prefix. The height origin cancels.
                    for(auto& row:rows){row[1]=0;row[2]=1;}
                }
                if(!accept){
                    cout<<"0 0 0 ";
                    continue;
                }
                for(int i=0;i<9;i++)copy(rows[i].begin(),rows[i].end(),m.rows[i].begin());
                for(int t=1;t<=L;t++)for(int j=0;j<m.width[t];j++){
                    auto& node=m.nodes[t][j];
                    node.g=rows[node.i][t];
                }
                Frac scores[3];
                m.compute(delta,scores);
                if(check){
                    m.replay(delta,scores);
                    for(int b:{0,1})if(accept&(1<<b))transport(text,rows,k,f,b,base[b]);
                }
                cout<<accept<<" "<<scores[f==3].a<<" "<<scores[2].a<<" ";
            }
        }
        cout<<endl;
    }
}
