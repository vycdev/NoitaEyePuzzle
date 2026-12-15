#pragma once
#include "walk.h"

struct Draw {
    Nine text;
    Key k;
    int A;
    void read(int alphabet){
        A=alphabet;
        text=read_nine(1);
        read_exact(k.S);
        read_exact(k.read);
        for(auto& row:text)for(int x:row)assert(x<A);
    }
    void load(int q,int size=2){
        k.load(A);
        for(int i=0;i<A;i++){
            int d=0;
            for(int j=0;j<N;j++)d+=k.swaps[i][j]!=j;
            assert(d==2*size || (!q && d==0));
        }
    }
};

struct Rule {
    int b, d, f; // initial deck, sign rule, frame
    bool up(int slot) const {return positive(slot,d);}
    bool legal(const Draw& a,const Bases& B) const{
        if(f==1)return true;
        for(auto& row:a.text)if(B[b][a.k.read[row[3]]]==5)return false;
        return true;
    }
    Perm mapping(const Draw& a,const Bases& B,Stream& stream) const{
        if(f==3)return identity();
        auto& k=a.k;
        auto& text=a.text[0];
        auto pos=inverse(B[b]);
        int x=k.read[text[1]],y=k.after[up(pos[66])][text[1]][k.read[text[2]]];
        assert(x!=y);
        Perm pi=stream.random(83);
        swap(pi[x],*find(pi.begin(),pi.end(),pos[66]));
        swap(pi[y],*find(pi.begin(),pi.end(),pos[5]));
        assert(pi[x]==pos[66] && pi[y]==pos[5]);
        return pi;
    }
    Nine simulate(const Draw& a,const Bases& B,const Perm& pi) const{
        auto& k=a.k;
        Nine rows;
        for(int p=0;p<9;p++){
            auto &row=rows[p];
            row.resize(L[p]+1);
            row[0]=B[b][74+p];row[1]=66;row[2]=5;
            Perm deck=pi;
            for(int t=f;t<=L[p];t++){
                int letter=a.text[p][t];
                int x=deck[k.read[letter]];
                row[t]=B[b][x];
                assert(t==1 || row[t]!=row[t-1]);
                auto& mov=k.after[up(x)][letter];
                Perm next;
                for(int j=0;j<N;j++)next[j]=deck[mov[j]];
                deck=next;
            }
            assert(row[1]==66 && row[2]==5);
        }
        return rows;
    }
    // Replay in actual deck coordinates. Follow every physical glyph through
    // the common movement then exchange the two pairs of landing slots.
    void replay(const Draw& a,const Bases& B,const Perm& pi,const Nine& rows) const{
        auto& k=a.k;
        auto pos=inverse(B[b]);
        Perm back,forward,exchange[30];
        for(int j=0;j<N;j++){
            forward[pi[k.S[j]]]=pi[j];
            back[pi[j]]=pi[k.S[j]];
            for(int u=0;u<a.A;u++)exchange[u][pi[j]]=pi[k.swaps[u][j]];
        }
        for(int p=0;p<9;p++){
            Perm loc=pos;
            int previous=-1;
            for(int t=f;t<=L[p];t++){
                int u=a.text[p][t];
                int x=find(loc.begin(),loc.end(),pi[k.read[u]])-loc.begin();
                assert(x==rows[p][t] && x!=previous);
                previous=x;
                bool plus[]={pos[x]%2==0,pos[x]%2==1,pos[x]<=40,pos[x]>40,true,false};
                auto& motion=plus[d]?forward:back;
                for(auto& z:loc)z=exchange[u][motion[z]];
            }
        }
    }
};

inline Rule choose(int b,int f,int i,bool fixed){
    return Rule{b,fixed?4+i%2:(i/2)%2*2+i%2,f};
}
