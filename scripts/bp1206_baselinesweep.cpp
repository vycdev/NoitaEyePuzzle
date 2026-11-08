#define CD1186_LIBRARY
#include "bm1203_solver.cpp"
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Memory en;double seconds;int mode;in>>en.name>>seconds>>mode>>en.r;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);auto ct=readrows(in),cr=readrows(in);en.sigma=readvec(in);in>>en.supplied;int tau;in>>tau;if(!in||en.supplied||tau)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));en.init();int status=0;long sat=0;
 try{for(int P:en.periods)for(int k:en.ks)for(int u:en.us)for(int e:en.es)for(int c:en.cs){if((++en.globals&127)==0)en.check();en.key=Key{};en.key.P=P;en.key.k=k;en.key.u=u;en.key.e=e;en.key.c=c;en.resetmaps();auto a=en.trial(ct,cr);sat+=a.status==1;}}catch(runtime_error&){status=2;}
 ofstream o(argv[2]);o<<"{\"status\":\""<<(status?"CAPPED":"COMPLETE_SWEEP")<<"\",\"global_settings\":"<<en.globals<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"sat_tuples\":"<<sat<<",\"relaxation_survivors\":"<<en.relaxed<<"}\n";
}
