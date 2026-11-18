// Included inside Solver. The same propagated states remain eligible until expanded.
bool ro_depth_order=false;

using State = shared_ptr<BeamState>;
using Frontier = multiset<State,BeamLess>;

struct DepthSchedule{
 map<int,Frontier> buckets;
 int next_depth=0,sweep_max=-1;
 void add(const State& node){buckets[node->depth].insert(node);}
 State pick(const Frontier& frontier,uint64_t expanded){
  State result=*frontier.rbegin();
  if(expanded%2==1){
   auto bucket=buckets.lower_bound(next_depth);
   if(bucket==buckets.end()||bucket->first>sweep_max){
    bucket=buckets.begin();
    sweep_max=buckets.rbegin()->first;
   }
   result=*bucket->second.rbegin();
   next_depth=bucket->first+1;
  }
  auto bucket=buckets.find(result->depth);
  auto entry=bucket->second.find(result);
  if(entry==bucket->second.end())throw runtime_error("depth queue lost a state");
  bucket->second.erase(entry);
  if(bucket->second.empty())buckets.erase(bucket);
  return result;
 }
};

struct Snapshots{
 static constexpr size_t resident_cap=96ull<<20;
 string filename;
 size_t words,bytes,in_memory=0;
 bool force_file;
 FILE* file=nullptr;
 uint64_t records=0,spilled_bytes=0;
 vector<uint8_t> buffer,scratch;
 Snapshots(const string& path,size_t cells,bool force):
     filename(path),words(cells),bytes(cells*sizeof(Mask)),force_file(force){}
 ~Snapshots(){if(file)fclose(file);}
 void save(BeamState& state,const vector<Mask>& domains){
  if(!force_file&&in_memory+bytes<=resident_cap){
   state.domains=domains;
   in_memory+=bytes;
   return;
  }
  if(!file){
   file=fopen(filename.c_str(),"w+b");
   if(!file)throw runtime_error("cannot create local queue spill");
   if(unlink(filename.c_str())!=0)throw runtime_error("cannot unlink local queue spill");
   buffer.resize(bytes);
   scratch.resize(compression_encode_scratch_buffer_size(COMPRESSION_LZ4));
  }
  const auto* raw=reinterpret_cast<const uint8_t*>(domains.data());
  size_t size=compression_encode_buffer(buffer.data(),buffer.size(),raw,bytes,
                                        scratch.data(),COMPRESSION_LZ4);
  if(size>=bytes)size=0;
  off_t offset=static_cast<off_t>(spilled_bytes);
  size_t stored=size?size:bytes;
  if(fseeko(file,offset,SEEK_SET)!=0||fwrite(size?buffer.data():raw,1,stored,file)!=stored)
   throw runtime_error("cannot write local queue spill");
  state.spill_offset=offset;
  state.packed_size=size;
  ++records;
  spilled_bytes+=stored;
 }
 void restore(BeamState& state,vector<Mask>& domains){
  if(state.spill_offset<0){
   domains=std::move(state.domains);
   in_memory-=bytes;
   return;
  }
  domains.resize(words);
  auto* raw=reinterpret_cast<uint8_t*>(domains.data());
  if(fseeko(file,state.spill_offset,SEEK_SET)!=0)
   throw runtime_error("cannot seek local queue spill");
  if(state.packed_size){
   size_t size=state.packed_size;
   if(fread(buffer.data(),1,size,file)!=size||
      compression_decode_buffer(raw,bytes,buffer.data(),size,nullptr,COMPRESSION_LZ4)!=bytes)
    throw runtime_error("cannot decode local queue spill");
  }else if(fread(raw,1,bytes,file)!=bytes){
   throw runtime_error("cannot read local queue spill");
  }
 }
};

uint64_t ro_spilled_records=0,ro_spilled_bytes=0;
int ro_all_key_cell(){
 int chosen=-1,best=100;
 for(int p=1;p<=a;++p)for(int r=0;r<n;++r){
  int cell=ix(p,r),size=pc(d[cell]);
  if(size>1&&size<best){chosen=cell;best=size;}
 }
 return chosen;
}
