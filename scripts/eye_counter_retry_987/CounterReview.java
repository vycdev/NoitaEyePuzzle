// Independent decompiler review of every supplied Game/UNKNOWN candidate function.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
public class CounterReview extends GhidraScript {
 Gson gson=new Gson();int budget=0;boolean constructorContext=false;String hx(Address a){return "0x"+a.toString();}
 String ex(Varnode v){budget=0;return origin(v,new HashSet<>(),0);}
 String origin(Varnode v,Set<Varnode> seen,int depth){
  if(v==null)return "null";if(depth>32)return "DEPTH";if(++budget>600)return "BUDGET";
  if(!v.isConstant()&&v.getSize()==4&&v.getAddress().equals(toAddr(0xe5371cL)))return "GAME";
  if(v.isConstant())return "C:"+Long.toHexString(v.getOffset());
  if(!seen.add(v))return "CYCLE";PcodeOp p=v.getDef();String s;
  if(p==null){ghidra.program.model.lang.Register reg=currentProgram.getRegister(v.getAddress(),v.getSize());s=constructorContext&&reg!=null&&reg.getName().equals("ECX")?"GAME":"INPUT:"+v.getAddress()+":"+(v.getHigh()==null?"?":v.getHigh().getName());}
  else if(p.getOpcode()==PcodeOp.COPY||p.getOpcode()==PcodeOp.CAST)s=origin(p.getInput(0),seen,depth+1);
  else if(p.getOpcode()==PcodeOp.LOAD&&p.getInput(1).isConstant()&&p.getInput(1).getOffset()==0xe5371cL)s="GAME";
  else if(p.getOpcode()==PcodeOp.CALL&&p.getInput(0).getOffset()==0x4371e0L)s="GAME";
  else {List<String> a=new ArrayList<>();for(int k=0;k<p.getNumInputs();k++)a.add(origin(p.getInput(k),new HashSet<>(seen),depth+1));s=p.getMnemonic()+"("+String.join(",",a)+")";}
  seen.remove(v);return s;
 }
 public void run()throws Exception {
  Path dest=Paths.get(getScriptArgs()[1]);Set<Long> done=new HashSet<>();if(Files.exists(dest))for(String l:Files.readAllLines(dest)){JsonObject o=JsonParser.parseString(l).getAsJsonObject();if(o.has("success")&&o.get("success").getAsBoolean())done.add(Long.decode(o.get("requested").getAsString()));}
  int functionTimeout=getScriptArgs().length>2?Integer.parseInt(getScriptArgs()[2]):10;String mode=getScriptArgs().length>3?getScriptArgs()[3]:"decompile";
  DecompInterface di=new DecompInterface();di.setSimplificationStyle(mode);if(mode.equals("normalize"))di.toggleCCode(false);di.openProgram(currentProgram);int count=0;
  try(java.io.BufferedWriter w=Files.newBufferedWriter(dest,StandardOpenOption.CREATE,StandardOpenOption.APPEND)){
   for(String l:Files.readAllLines(Paths.get(getScriptArgs()[0]))){if(monitor.isCancelled())break;if(l.isBlank())continue;String[] cols=l.strip().split("\\s+");long v=Long.decode(cols[0]);if(done.contains(v))continue;Address a=toAddr(v);Function f=getFunctionContaining(a);boolean guided=false;String boundaryError=null;if(f==null&&cols.length>1){try{Address entry=toAddr(Long.decode(cols[1]));f=getFunctionAt(entry);if(f==null){disassemble(entry);f=createFunction(entry,null);guided=f!=null;}}catch(Exception e){boundaryError=e.toString();}}Map<String,Object> m=new LinkedHashMap<>();m.put("requested",hx(a));m.put("function",f==null?null:hx(f.getEntryPoint()));m.put("guided_boundary_creation",guided);if(boundaryError!=null)m.put("boundary_error",boundaryError);
    if(f!=null){constructorContext=f.getEntryPoint().getOffset()==0x5bc6d0L;m.put("known_constructor_this_seed",constructorContext);m.put("name",f.getName(true));m.put("simplification",mode);m.put("function_timeout",functionTimeout);DecompileResults d=di.decompileFunction(f,functionTimeout,monitor);boolean success=d.getHighFunction()!=null&&(mode.equals("normalize")||d.decompileCompleted());m.put("success",success);m.put("error",d.getErrorMessage());if(success){
     if(d.getDecompiledFunction()!=null)Files.writeString(dest.getParent().resolve("review_"+f.getEntryPoint()+".c"),d.getDecompiledFunction().getC());List<Object> accesses=new ArrayList<>();Iterator<PcodeOpAST> it=d.getHighFunction().getPcodeOps();
     while(it.hasNext()){PcodeOpAST p=it.next();int oc=p.getOpcode();if(oc!=PcodeOp.LOAD&&oc!=PcodeOp.STORE&&oc!=PcodeOp.CALL&&oc!=PcodeOp.CALLIND)continue;Map<String,Object> r=new LinkedHashMap<>();r.put("address",hx(p.getSeqnum().getTarget()));r.put("operation",p.getMnemonic());if(oc==PcodeOp.LOAD||oc==PcodeOp.STORE){r.put("pointer",ex(p.getInput(1)));r.put("memory_size",oc==PcodeOp.LOAD?p.getOutput().getSize():p.getInput(2).getSize());if(oc==PcodeOp.STORE)r.put("value",ex(p.getInput(2)));}else{List<String> args=new ArrayList<>();for(int k=0;k<p.getNumInputs();k++)args.add(ex(p.getInput(k)));r.put("inputs",args);}accesses.add(r);}m.put("accesses",accesses);
    }}w.write(gson.toJson(m));w.newLine();w.flush();if(++count%25==0)println("RETRY_REVIEW "+count);
   }
  }di.dispose();println("RETRY_REVIEW_DONE "+count);
 }
}
