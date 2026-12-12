// Full enumeration in natural window order. Index by positions in the deck.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Deck = array<unsigned char,83>;

int main(){
    vector<int> target(118);
    for(auto &x:target) cin>>x;
    string word;
    int block,move,size;
    while(cin>>word>>block>>move>>size){
        if(word=="-")word="";
        vector<int> src(size);
        for(auto &x:src)cin>>x;
        int nod=0,diverse=0,both=0,exact=0,peak=-1,arg=-1,legalmax=-1;
        for(int i=0;i+118<=size;i++){
            Deck d;
            for(int j=0;j<83;j++)d[j]=j;
            int last[83]={};
            int prev=-1,distinct=0;
            bool ok=true,match=true;
            for(int t=0;t<118;t++){
                for(int j=0;j<(block?int(word.size()):1);j++){
                    switch(word[block?j:t%4]){
                        case 'A': swap(d[0],d[1]); break;
                        case 'W': rotate(d.begin(),d.begin()+1,d.end()); break;
                        case 'S': rotate(d.begin(),d.end()-1,d.end()); break;
                        case 'D': reverse(d.begin(),d.end()); break;
                    }
                }
                int p=src[i+t],v=d.at(p);
                ok &= prev!=v;
                distinct+=last[v]==0;
                match &= target[t]==last[v];
                last[v]=t+1;
                prev=v;
                if(move) rotate(d.begin(),d.begin()+p,d.begin()+p+1);
            }
            nod+=ok;
            diverse+=distinct>=68;
            both+=ok && distinct>=68;
            exact+=match;
            if(distinct>peak) {peak=distinct;arg=i;}
            if(ok)legalmax=max(legalmax,distinct);
        }
        cout<<nod<<" "<<diverse<<" "<<both<<" "<<exact<<" "<<peak<<" "<<arg<<" "<<legalmax<<"\n";
    }
}
