// Independent class rejection using W796's original simulator on even slots.
#include "practice.h"

void matching(Draw& a,int size,const Perm& on){
    auto &k=a.k;
    k.inv=inverse(k.S);
    for(int u=0;u<a.A;u++){
        auto &T=k.swaps[u];
        T=identity();
        if(on[u])for(int j=0;j<size;j++){
            int x=getchar(),y=getchar();
            assert(x>=0 && x<83 && y>=0 && y<83 && x!=y && T[x]==x && T[y]==y);
            swap(T[x],T[y]);
        }
        for(int v=0;v<N;v++){
            k.after[0][u][v]=k.inv[T[v]];
            k.after[1][u][v]=k.S[T[v]];
        }
        for(int j=0;j<a.A;j++){
            assert(k.S[k.read[j]]!=k.read[u]);
            for(int s=0;s<2;s++)assert(k.after[s][u][k.read[j]]!=k.read[u]);
        }
    }
}

Perm assign(int b,int d,int f,const Nine& rows,Stream& stream){
    int x=b?54:66,z=b?68:5;
    bool reverse=!positive(x,d);
    Perm pi;pi.fill(255);
    bool taken[N]{};
    if(f==1){
        pi[rows[0][1]]=x;
        pi[rows[0][2]]=z;
        taken[x]=true;
    }else pi[z]=z;
    taken[z]=true;
    auto random=stream.random(83);
    int prev[2]{};
    for(int i=0;i<83;i++){
        if(pi[i]==255){
            int &j=prev[i&1];
            while(j<83 && (taken[random[j]] || (positive(random[j],d)^reverse)!=(i%2==0)))j++;
            assert(j<83);
            pi[i]=random[j++];
            taken[pi[i]]=true;
        }
        assert((positive(pi[i],d)^reverse)==(i%2==0));
    }
    assert(inverse(inverse(pi))==pi);
    return pi;
}

int main(int argc,char** argv){
    assert(argc==6);
    int A=stoi(argv[1]),n=stoi(argv[2]),target=stoi(argv[3]),fixed=stoi(argv[4]);
    Stream stream(stoull(argv[5]));
    Bases B;read_exact(B);
    int count[40]{},reject[40]{};
    for(int j=0;j<n;j++){
        Draw a;
        a.read(A);
        for(int q=0;q<2;q++){
            Perm on{};
            assert(fread(on.data(),1,A,stdin)==size_t(A));
            for(int t=0;t<5;t++){
                matching(a,array<int,5>{2,3,4,6,8}[t],on);
                for(int f:{1,3}){
                    int id=8*t+4*q+f-1;
                    if(min(count[id],count[id+1])==target)continue;
                    Nine signedRows;
                    if(!fixed)signedRows=a.k.simulate(a.text,f,false,false,true);
                    for(int b:{0,1}){
                        int cell=id+b;
                        int& i=count[cell];
                        if(i==target)continue;
                        Rule rule=choose(b,f,i,fixed);
                        if(fixed && !(i%2))for(int u=0;u<A;u++)swap(a.k.after[0][u],a.k.after[1][u]);
                        Nine rows=fixed?a.k.simulate(a.text,f,true,false):signedRows;
                        if(fixed && !(i%2))for(int u=0;u<A;u++)swap(a.k.after[0][u],a.k.after[1][u]);
                        if(f==1){
                            if(rows[0][1]%2 || rows[0][2]%2==b){reject[cell]++;continue;}
                        }else{
                            bool ok=true;
                            for(auto& row:rows)ok&=row[3]!=(b?68:5);
                            if(!ok){reject[cell]++;continue;}
                        }
                        int d=2*(i/2%2)+i%2;
                        auto pi=assign(b,d,f,rows,stream);
                        for(int p=0;p<9;p++){
                            auto& row=rows[p];
                            for(int r=f;r<=L[p];r++)row[r]=B[b][pi[row[r]]];
                            row[0]=B[b][74+p];
                            if(f==3){row[1]=66;row[2]=5;}
                            assert(row[1]==66 && row[2]==5 && row[3]!=5);
                        }
                        if(i<100){
                            bool reverse=!fixed && !positive(b?54:66,d);
                            if(reverse)swap(a.k.S,a.k.inv);
                            rule.replay(a,B,pi,rows);
                            if(reverse)swap(a.k.S,a.k.inv);
                        }
                        putchar(cell);
                        emit_counts(rows,B);
                        i++;
                    }
                }
            }
        }
    }
    assert(getchar()==EOF);
    for(int z=0;z<40;z++){
        cerr<<count[z]<<" "<<reject[z]<<"\n";
    }
    return 0;
}
