// Independent complete forward transition-chart census for arithmetic puzzles.
// Enumerates every q, unlike the inverse solver's first-source-symbol loop.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <vector>
int main(int argc,char**argv){
    if(argc!=4)return 2;
    int model=std::stoi(argv[1]),N=std::stoi(argv[2]),A=std::stoi(argv[3]),B;std::cin>>B;
    std::vector<std::vector<int>>c(B);for(auto&r:c){int n;std::cin>>n;r.resize(n);for(auto&x:r)std::cin>>x;}
    if(!std::cin)return 3;
    auto clock=std::chrono::steady_clock::now();std::vector<std::array<int,4>>keys;
    unsigned long long visited=0,events=0;
    std::vector<int>table(A*N);
    for(int k=1;k<N;++k)for(int u=0;u<N-1;++u)for(int v=0;v<N-1;++v){
        std::fill(table.begin(),table.end(),-1);
        for(int previous=0;previous<A;++previous)for(int source=0;source<A;++source){
            int h=model==0?u*previous+v*previous*previous:u*(previous*(previous+1)/2)+v*(previous%3);
            int step=(source+h)%(N-1)+1;int delta=k*step%N;
            if(table[previous*N+delta]!=-1)return 4;
            table[previous*N+delta]=source;
        }
        for(int q=0;q<N;++q){++visited;bool valid=true;
            for(auto&r:c){int previous=0,value=q;
                for(int output:r){++events;int delta=(output-value+N)%N;
                    int source=table[previous*N+delta];if(source<0){valid=false;break;}
                    previous=source;value=output;
                }if(!valid)break;
            }
            if(valid)keys.push_back({k,u,v,q});
        }
    }
    std::sort(keys.begin(),keys.end());
    std::cout<<"{\"status\":\"COMPLETE\",\"whole_keys\":"<<visited<<",\"events\":"<<events<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-clock).count()<<",\"keys\":[";
    for(size_t i=0;i<keys.size();++i){if(i)std::cout<<",";std::cout<<"[";for(int j=0;j<4;++j){if(j)std::cout<<",";std::cout<<keys[i][j];}std::cout<<"]";}
    std::cout<<"]}\n";
}
