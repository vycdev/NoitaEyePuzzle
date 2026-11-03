// Decompiler SSA pointer provenance for the Noita puzzle's Game counter.
// Unresolved provenance is retained; this script never infers absence from a cap.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
public class CounterFlow extends GhidraScript {
 Gson gson=new GsonBuilder().setPrettyPrinting().create();long singleton,getter,ctor,offset;DecompInterface di;Path out;
 String hx(Address a){return "0x"+a.toString();}
 String expr(Varnode v,Set<Varnode> seen,int depth){
  if(v==null)return "null";if(depth>32)return "DEPTH";
  if(!v.isConstant()&&v.getAddress().equals(toAddr(singleton))&&v.getSize()==4)return "GAME";
  if(v.isConstant())return "C:"+Long.toHexString(v.getOffset());
  if(!seen.add(v))return "CYCLE";
  PcodeOp def=v.getDef();String result;
  if(def==null){HighVariable h=v.getHigh();if(h instanceof HighParam)result="P:"+((HighParam)h).getSlot();else result="INPUT:"+v.getAddress()+":"+(h==null?"?":h.getName());}
  else {int op=def.getOpcode();
   if(op==PcodeOp.COPY||op==PcodeOp.CAST||op==PcodeOp.INT_ZEXT||op==PcodeOp.INT_SEXT)result=expr(def.getInput(0),seen,depth+1);
   else if(op==PcodeOp.CALL){long t=def.getInput(0).getOffset();if(def.getInput(0).getAddress().equals(toAddr(getter)))result="GAME";else {List<String>args=new ArrayList<>();args.add(Long.toHexString(t));for(int k=1;k<def.getNumInputs();k++)args.add(expr(def.getInput(k),new HashSet<>(seen),depth+1));result="RET("+String.join(",",args)+")";}}
   else if(op==PcodeOp.LOAD){Varnode a=def.getInput(1);result=a.isConstant()&&a.getOffset()==singleton?"GAME":"LOAD("+expr(a,seen,depth+1)+")";}
   else if(op==PcodeOp.INT_ADD||op==PcodeOp.INT_SUB||op==PcodeOp.PTRSUB)result=(op==PcodeOp.INT_SUB?"SUB":"ADD")+"("+expr(def.getInput(0),seen,depth+1)+","+expr(def.getInput(1),seen,depth+1)+")";
   else if(op==PcodeOp.PTRADD)result="PTRADD("+expr(def.getInput(0),seen,depth+1)+","+expr(def.getInput(1),seen,depth+1)+","+expr(def.getInput(2),seen,depth+1)+")";
   else if(op==PcodeOp.MULTIEQUAL){List<String>s=new ArrayList<>();for(int j=0;j<def.getNumInputs();j++)s.add(expr(def.getInput(j),new HashSet<>(seen),depth+1));result="PHI("+String.join("|",s)+")";}
   else result="OP:"+def.getMnemonic()+":"+def.getSeqnum().getTarget();
  }
  seen.remove(v);return result;
 }
 String ex(Varnode v){return expr(v,new HashSet<>(),0);}
 public void run()throws Exception{
  String[]a=getScriptArgs();out=Paths.get(a[0]);boolean oct=a[1].equals("october");singleton=oct?0xe5371cL:0x122374cL;getter=oct?0x4371e0L:0x439bb0L;ctor=oct?0x5bc6d0L:0x635c20L;offset=oct?0xb8L:0xc0L;
  Path req=out.resolve("flow_requests.txt");TreeSet<Long>entries=new TreeSet<>();
  if(Files.exists(req))for(String line:Files.readAllLines(req))if(!line.isBlank())entries.add(Long.decode(line.strip()));
  for(Reference r:getReferencesTo(toAddr(getter))){Function f=getFunctionContaining(r.getFromAddress());if(f!=null)entries.add(f.getEntryPoint().getOffset());}
  for(Reference r:getReferencesTo(toAddr(singleton))){Function f=getFunctionContaining(r.getFromAddress());if(f!=null)entries.add(f.getEntryPoint().getOffset());}
  entries.add(ctor);entries.remove(oct?0x5a7c20L:0x61ed60L);di=new DecompInterface();di.openProgram(currentProgram);
  int count=0;Path flow=out.resolve("flow.jsonl");Set<Long>done=new HashSet<>();if(Files.exists(flow))for(String line:Files.readAllLines(flow)){JsonObject old=JsonParser.parseString(line).getAsJsonObject();done.add(Long.decode(old.get("function").getAsString()));}entries.removeAll(done);
  try(java.io.BufferedWriter writer=Files.newBufferedWriter(flow,StandardOpenOption.CREATE,StandardOpenOption.APPEND)){
   for(long ent:entries){if(monitor.isCancelled())break;Function f=getFunctionAt(toAddr(ent));if(f==null)continue;Map<String,Object>m=new LinkedHashMap<>();m.put("function",hx(f.getEntryPoint()));m.put("name",f.getName());m.put("signature",f.getSignature().toString());DecompileResults d=di.decompileFunction(f,30,monitor);m.put("success",d.decompileCompleted());m.put("error",d.getErrorMessage());
    if(d.decompileCompleted()){
     HighFunction hf=d.getHighFunction();List<Object>ops=new ArrayList<>();Iterator<PcodeOpAST>it=hf.getPcodeOps();while(it.hasNext()){PcodeOpAST p=it.next();int oc=p.getOpcode();if(oc==PcodeOp.LOAD||oc==PcodeOp.STORE||oc==PcodeOp.CALL||oc==PcodeOp.CALLIND||oc==PcodeOp.RETURN){Map<String,Object>q=new LinkedHashMap<>();q.put("address",hx(p.getSeqnum().getTarget()));q.put("op",p.getMnemonic());q.put("asm",String.valueOf(getInstructionAt(p.getSeqnum().getTarget())));if(oc==PcodeOp.LOAD&&p.getOutput()!=null)q.put("memory_size",p.getOutput().getSize());if(oc==PcodeOp.STORE)q.put("memory_size",p.getInput(2).getSize());List<String>inputs=new ArrayList<>();for(int k=0;k<p.getNumInputs();k++){if(k==0&&oc==PcodeOp.CALL){Address target=p.getInput(0).getAddress();inputs.add(target.getAddressSpace().equals(currentProgram.getAddressFactory().getDefaultAddressSpace())?"C:"+Long.toHexString(target.getOffset()):"EXTERNAL:"+target.toString());}else inputs.add(ex(p.getInput(k)));}q.put("inputs",inputs);if(p.getOutput()!=null)q.put("output",ex(p.getOutput()));ops.add(q);}}m.put("ops",ops);List<Object>bulk=new ArrayList<>();InstructionIterator raw=currentProgram.getListing().getInstructions(f.getBody(),true);while(raw.hasNext()){Instruction ri=raw.next();String asm=ri.toString().toUpperCase();if(asm.contains("REP")&&(asm.contains("MOVS")||asm.contains("STOS")))bulk.add(Map.of("address",hx(ri.getAddress()),"asm",ri.toString()));}m.put("bulk_instructions",bulk);
     // Local full C is ignored bulk, for review of candidate paths only.
     Files.writeString(out.resolve("f_"+Long.toHexString(ent)+".c"),d.getDecompiledFunction().getC());
    }
    writer.write(gson.toJsonTree(m).toString());writer.newLine();writer.flush();if(++count%100==0)println("COUNTER_FLOW "+count+"/"+entries.size());
   }
  }
  Files.writeString(out.resolve("flow_meta.json"),gson.toJson(Map.of("requested",entries.size(),"processed",count,"limits","SSA expressions retain unsupported operations and unknown parameters; downstream reconciliation must not drop them."))+"\n");di.dispose();println("COUNTER_FLOW_DONE "+count);
 }
}
