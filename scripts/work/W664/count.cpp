// Count shared-name paths with >=4 cross-predictions by choosing the
// source index at each repeated rank. Expand singleton gaps only on request.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <cstdint>
using namespace std;
using Count=int64_t;
Count binom[32][32];
struct Node {
    int pos,prev;
};
struct Packet {
    string track[2];
    int total[26]{},code[2][18],length[2]{13,18};
    int prefix[2][19][26]{};
    void init() {
        for(int l=0;l<=1;++l) {
            assert(track[l].size()==unsigned(length[l]));
            for(int j=0;j<length[l];++j) {
                int x=track[l][j]-'A';
                ++total[x]; code[l][j]=x;
                copy(prefix[l][j],prefix[l][j]+26,prefix[l][j+1]);
                ++prefix[l][j+1][x];
            }
        }
    }
};
struct Scan {
    const Packet &text;
    int w[31],number[83]{},head[83],symbol[31],source[31],consumed[31];
    Node nodes[31];
    int size=0;
    Count hist[6][19]{};
    int expand;
    explicit Scan(const Packet& t):text(t) {}
    void emit(int j,int start,int used,unsigned path,int cap,int ties) {
        if(start==31) {
            cout<<cap<<' '<<ties<<' '<<path<<' ';
            return;
        }
        if(j<size && nodes[j].pos==start) {
            assert(used==consumed[j]);
            emit(j+1,start+1,used+1-source[j],path|(unsigned(source[j])<<start),cap,ties);
        } else {
            int need=(j<size?consumed[j]:13)-used;
            if(need) emit(j,start+1,used+1,path,cap,ties);
            if(need<(j<size?nodes[j].pos:31)-start)
                emit(j,start+1,used,path|(1u<<start),cap,ties);
        }
    }
    void visit(int j,int start,int used,Count mass) {
        if(j==size) {
            int dist[26]; copy(text.total,text.total+26,dist);
            int ties=0;
            unsigned fi=0;
            for(int i=0;i<size;++i) {
                if(nodes[i].prev!=i) --dist[symbol[i]];
                if(!source[i]) fi|=1u<<nodes[i].prev;
            }
            for(int i=0;i<size;++i)
                if(source[i] && (fi&(1u<<nodes[i].prev))) ++ties;
            if(ties<4) return;
            int cap=*max_element(dist,dist+26);
            assert(cap<=5);
            if(expand==2) {
                // All occurrences of a rank must share a residue. At d
                // distinct ranks all d residues occur, so this suffices.
                int residue[31];
                for(int i=0;i<size;++i) {
                    int c=symbol[i],a=consumed[i],b=nodes[i].pos-a;
                    residue[i]=(text.prefix[0][a][c]+text.prefix[1][b][c])%dist[c];
                    if(residue[i]!=residue[nodes[i].prev]) return;
                }
                bool common=true;
                for(int c=0;c<26;++c)
                    if(dist[c]!=min(cap,text.total[c])) common=false;
                if(common) hist[0][ties]+=mass*binom[31-start][13-used];
            }
            hist[cap][ties]+=mass*binom[31-start][13-used];
            if(expand==1) emit(0,0,0,0,cap,ties);
            return;
        }
        int p=nodes[j].pos,prev=nodes[j].prev,gap=p-start;
        int lo=max(used,p-18),hi=min(13,used+gap);
        for(int a=lo;a<=hi;++a) for(int l=0;l<=1;++l) {
            int k=l?p-a:a;
            if(k==text.length[l]) continue;
            int c=text.code[l][k];
            if(prev!=j && c!=symbol[prev]) continue;
            symbol[j]=c; source[j]=l; consumed[j]=a;
            visit(j+1,p+1,a+1-l,mass*binom[gap][a-used]);
        }
    }
    void run(int detail) {
        expand=detail;
        fill(head,head+83,-1);
        int possible=0;
        for(int p=0;p<31;++p) {
            cin>>w[p];
            possible+=(number[w[p]]++>0);
        }
        if(possible>=4) {
            for(int p=0;p<31;++p) if(number[w[p]]>1) {
                int &h=head[w[p]];
                if(h<0) h=size;
                nodes[size++]={p,h};
            }
            visit(0,0,0,1);
        }
        if(expand!=1) for(int cap=0;cap<=5;++cap)
            for(int t=4;t<=18;++t) if(hist[cap][t]) cout<<cap<<' '<<t<<' '<<hist[cap][t]<<' ';
        cout<<'\n';
    }
};
int main(){
    for(int i=0;i<32;++i) {
        binom[i][0]=1;
        for(int j=1;j<=i;++j) binom[i][j]=binom[i-1][j-1]+binom[i-1][j];
    }
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,expand;
    while(cin>>n>>expand) {
        Packet t;
        cin>>t.track[0]>>t.track[1];
        t.init();
        while(n--) { Scan s(t); s.run(expand); }
    }
}
