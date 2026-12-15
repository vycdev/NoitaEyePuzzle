// One word of each length through 12 plus multiples of W762 literals.
// Periods 1..6 divide some m in 7..12. The phase-zero coefficient
// of each word can be absorbed in G, leaving 51 + 8 = 59 columns.
#pragma once
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

struct WordChecks {
    using U=uint64_t;
    using Pair=std::array<U,2>;
    std::vector<Pair> byTime;
    void read(int nt){
        const std::u32string words[]={U"NOITA", U"SAMPO", U"LUMIKKI", U"SALAKIELI", U"KIRJOKANSI",
          U"TAIVAANNUPPI", U"KORTITRIIMUJA", U"EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE"};
        for(int t=0;t<nt;++t){
            Pair row{};
            int c=0;
            for(int m=7;m<=12;++m){
                int phase=t%m;
                if(phase) row[0]|=U(1)<<(c+phase-1);
                c+=m-1;
            }
            for(const auto& word:words){
                int digit=word[t%word.size()]%3;
                if(digit) row[digit-1]|=U(1)<<c;
                ++c;
            }
            Pair input;
            std::cin>>input[0]>>input[1];
            assert(c==59 && std::cin && input==row);
            byTime.push_back(row);
        }
    }
    void accumulate(Pair &sum,int t,int sign)const{
        const Pair &row=byTime[t];
        U x=sum[0],y=sum[1],a=row[sign<0],b=row[sign>0];
        sum[0]=(x&~(a|b)) | (a&~(x|y)) | (b&y);
        sum[1]=(y&~(a|b)) | (b&~(x|y)) | (a&x);
    }
};
