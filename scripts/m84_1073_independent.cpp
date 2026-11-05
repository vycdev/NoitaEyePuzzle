// Separate forward-chart enumerator: build live survivor lists, try all letters.
#include <array>
#include <chrono>
#include <iostream>
#include <vector>
int main(int argc,char**argv){
 if(argc!=4)return 2;int model=std::stoi(argv[1]),n=std::stoi(argv[2]),alpha=std::stoi(argv[3]),bodies;std::cin>>bodies;
 std::vector<std::vector<int>>packet(bodies);for(auto&r:packet){int size;std::cin>>size;r.resize(size);for(int&x:r)std::cin>>x;}
 auto start=std::chrono::steady_clock::now();std::vector<std::array<int,3>>keys;unsigned long long count=0,events=0;
 int modulus=model==1?n:n-1;
 for(int slope=0;slope<modulus;slope++)for(int carry=0;carry<modulus;carry++)for(int reset=0;reset<n;reset++){
  count++;bool lawful=true;
  for(auto&row:packet){int previous=reset,clock=0;
   for(int symbol:row){events++;int list[128],used=0,origin=0,period=model==2?11:model==3?3:7;
    if(model==1)origin=(slope*clock+carry*(clock/7))%n;
    for(int offset=0;offset<n;offset++){int label=(origin+offset)%n;if(label!=previous)list[used++]=label;}
    int found=0;
    for(int source=0;source<alpha;source++){
     int index=source;
     if(model!=1){index=(source+slope*clock+carry*(clock/period))%(n-1);
      if(model==2){int cut=n/2;if(index>=cut)index=n-2-(index-cut);}
      if(model==3){int k=0,chosen=-1;for(int rem=0;rem<3;rem++)for(int j=rem;j<n-1;j+=3){if(k++==index)chosen=j;}index=chosen;}}
     if(list[index]==symbol)found++;
    }
    if(found!=1){lawful=false;break;}previous=symbol;clock++;
   }if(!lawful)break;
  }if(lawful)keys.push_back({slope,carry,reset});
 }
 std::cout<<"{\"status\":\"COMPLETE\",\"visits\":"<<count<<",\"events\":"<<events<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"keys\":[";
 for(size_t k=0;k<keys.size();k++){if(k)std::cout<<",";std::cout<<"["<<keys[k][0]<<","<<keys[k][1]<<","<<keys[k][2]<<"]";}std::cout<<"]}\n";
}
