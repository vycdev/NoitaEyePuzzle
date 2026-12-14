#pragma once
#include "cover.hpp"
#include <fstream>
#include <map>
#include <string>
#include <cstring>
using Byte=unsigned char;
using Panel=std::array<Byte,137>;
using Paths=std::array<Panel,9>;
using Row=std::array<Byte,82>;
using Table=std::array<Row,82>;
using Weights=std::array<int,8>;
struct Data {
    Byte lens[9];
    Paths paths[4]{};
    Table raw[167];
    Data() {
        std::ifstream in("generated/work_W740/tables.bin",std::ios::binary);
        in.read((char*)lens,9);
        for(int f=0;f<4;++f){
            int c=f%2?3:1;
            for(int j=0;j<9;++j)
                in.read((char*)&paths[f][j][c],lens[j]-c);
        }
        in.read((char*)raw,sizeof raw);
        assert(in&&in.peek()==EOF);
        for(auto &q:raw)for(auto row:q){
            std::sort(row.begin(),row.end());
            for(int i=0;i<82;++i)assert(row[i]==i);
        }
    }
    void tables(int variant,Table &q,Table &inv) const {
        for(int j=0;j<82;++j) {
            q[j]=raw[variant/4][variant&2?81-j:j];
            for(int i=0;i<82;++i)inv[j][q[j][i]]=i;
        }
        if(variant%2)std::swap(q,inv);
    }
    void zpath(int f,int use_z,int init,const Table &q,const Table &inv,Paths &z) const {
        for(int j=0;j<9;++j){
            int r=init;
            for(int c=f%2?3:1;c<lens[j];++c) {
                int y=paths[f][j][c];
                z[j][c]=inv[r][y];
                r=use_z?z[j][c]:y;
            }
        }
        std::array<int,9> row;
        row.fill(init);
        for(int c=f%2?3:1;c<137;++c)for(int j=0;j<9;++j)if(lens[j]>c){
            const auto &line=q[row[j]];
            int y=paths[f][j][c];
            int x=std::find(line.begin(),line.end(),y)-line.begin();
            assert(x==z[j][c]);
            row[j]=use_z?x:y;
        }
    }
};
