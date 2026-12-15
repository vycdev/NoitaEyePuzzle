// Anonymous necessary reader sets under arbitrary changes of mark.
// A physical slot j at time t carries coordinate S^t[j]. After removing
// the common shuffle just the exchange changes those coordinates.
#define W791_LIBRARY
#include "../W791/support.cpp"
#include <cstring>
struct Law {
    int n;
    Deck s{},inv{},x{},y{};
    Mask incident[N]{};
    Law(int n,const unsigned char *g,const unsigned char *q,int a,int b):n(n){
        for(int j=0;j<n;j++){s[j]=g[j];inv[g[j]]=j;}
        for(int r=0;r<n;r++){
            x[r]=q[r]; y[r]=q[(a*r+b)%n];
            incident[g[x[r]]]|=bit(r);
            incident[g[y[r]]]|=bit(r);
        }
    }
    // Position route. Follow only the requested card, stepping through
    // earlier possible readers. An exchange may touch the card only if
    // it was the observed card exactly when its starting slot was read.
    Mask path(int start,int t,const unsigned char *row,const Mask *previous) const{
        Mask possible=bit(start);
        for(int i=0;i<t;i++){
            Mask R=previous[i],next=0;
            bool same=row[i]==row[t];
            for(Mask u=possible;u;u&=u-1){
                int j=low(u);
                if(!same && R==bit(j)) continue;
                int k=inv[j];
                next|=bit(k);
                Mask eligible=R&incident[j]&(same?bit(j):~bit(j));
                while(eligible){
                    int r=low(eligible);
                    eligible&=eligible-1;
                    next|=bit(k^x[r]^y[r]);
                }
            }
            possible=next;
        }
        return possible;
    }
    // Occupant route. Combine alternatives simultaneously, never chaining
    // several legal swaps in the same step. Off is always possible.
    Mask update(int label,CardSets &state,const Deck& before,const Deck& after) const{
        Mask readers=0,g=bit(label);
        for(int j=0;j<n;j++) if(state[before[j]]&g) readers|=bit(j);
        if(pop(readers)==1) state[before[low(readers)]]=g;
        int m=0,via[2*N];Mask add[2*N];
        for(Mask u=readers;u;u&=u-1){
            int r=low(u);
            int i=after[x[r]],j=after[y[r]];
            via[m]=i; add[m++]=state[j]&(before[r]==j?g:~g);
            via[m]=j; add[m++]=state[i]&(before[r]==i?g:~g);
        }
        for(int i=0;i<m;i++) state[via[i]]|=add[i];
        return readers;
    }
};
struct Input {
    int n,H,end=0;
    const unsigned char *obs,*b;
    Deck power[145]{},where{};
    const unsigned char *rows[9]{};
    int sizes[9]{};
    Input(int n,int H,int f,const unsigned char *B,const unsigned char *S,const unsigned char *raw):
          n(n),H(H),obs(raw),b(B){
        for(int h=0;h<H;h++){
            sizes[h]=raw[h*143]-f;
            rows[h]=raw+h*143+1+f;
            end=max(end,sizes[h]);
        }
        for(int i=0;i<n;i++){power[0][i]=i;where[b[i]]=i;}
        for(int t=0;t<end;t++) for(int j=0;j<n;j++) power[t+1][j]=power[t][S[j]];
    }
    void run(const Law &law,int *out,const unsigned char *known=nullptr) const {
        CardSets state[9];
        Mask past[9][143],one=0;
        for(int h=0;h<H;h++) for(int j=0;j<n;j++) state[h][j]=bit(b[j]);
        int mx=0,fail[3]={-1,-1,-1},cnt=0;
        vector<Mask> sets;
        for(int t=0;t<end;t++){
            for(int h=0;h<H;h++) if(t<sizes[h]){
                int g=rows[h][t];
                Mask r=law.update(g,state[h],power[t],power[t+1]);
                Mask other=law.path(where[g],t,rows[h],past[h]);
                assert(other==r && r);
                past[h][t]=r;
                if(known) assert(r&bit(known[143*h+t]));
                if(!(r&(r-1))) one|=r;
                else if(!(r&one)) sets.push_back(r);
                cnt++;
            }
            Mask taken=one;
            int k=pop(one);
            for(Mask v:sets) if(!(v&taken)){
                taken|=v;
                k++;
            }
            if(k>mx){
                assert(pack(one,sets)==k);
                mx=k;
                int thresholds[]={27,30,37};
                for(int l=0;l<3;l++) if(fail[l]<0 && mx>thresholds[l]) fail[l]=t;
            }
            if(mx>37) break;
        }
        for(int i=0;i<3;i++) out[i]=fail[i];
        out[3]=mx;out[4]=pop(one);out[5]=cnt;
    }
};
extern "C" void grid(int n,int h,int f,const unsigned char *b,const unsigned char *s,
                     const unsigned char *q,const unsigned char *rows,int a,int c,int *out,
                     const unsigned char *known){
    Input p(n,h,f,b,s,rows);
    if(a>=0) p.run(Law(n,s,q,a,c),out,known);
    else for(int i=0;i<n;i++) for(int j=0;j<n;j++)
        p.run(Law(n,s,q,i,j),out+6*(n*i+j));
}
extern "C" int tiny_reach(){
    int total=0;
    constexpr int n=3;
    unsigned char b[n]={0,1,2};
    Deck s{},q{};
    for(int i=0;i<n;i++) s[i]=q[i]=i;
    do{
        do{
            for(int a=0;a<n;a++) for(int c=0;c<n;c++){
                Law M(n,s.data(),q.data(),a,c);
                for(int sequence=0;sequence<81;sequence++) for(int mask=0;mask<16;mask++){
                    unsigned char row[143]={4},read[143]={};
                    Deck live{};
                    copy(b,b+n,live.begin());
                    for(int i=0,z=sequence;i<4;i++,z/=n){
                        int r=z%n;
                        read[i]=r;
                        row[i+1]=live[r];
                        auto old=live;
                        for(int j=0;j<n;j++) live[j]=old[s[j]];
                        if((mask>>i)&1) swap(live[q[r]],live[q[(a*r+c)%n]]);
                    }
                    int v[6];Input p(n,1,0,b,s.data(),row);
                    p.run(M,v,read);
                    int used=0;for(int j=0;j<4;j++) used|=1<<read[j];
                    assert(v[3]<=__builtin_popcount(used));
                    total++;
                }
            }
        }while(next_permutation(q.begin(),q.begin()+n));
    }while(next_permutation(s.begin(),s.begin()+n));
    return total;
}
