// Static anchor/call/reference export. Only requested short excerpts are committed.
import ghidra.app.util.headless.HeadlessScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import ghidra.framework.options.Options;
import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
public class CounterExport extends HeadlessScript {
 Gson gson=new GsonBuilder().setPrettyPrinting().create(); Path out;
 String hx(Address a){return "0x"+a.toString();}
 void write(String name,Object o)throws Exception{Files.writeString(out.resolve(name),gson.toJson(o)+"\n");}
 Map<String,Object> ref(Reference r){Map<String,Object> x=new LinkedHashMap<>();x.put("from",hx(r.getFromAddress()));x.put("type",r.getReferenceType().toString());Function f=getFunctionContaining(r.getFromAddress());x.put("function",f==null?null:hx(f.getEntryPoint()));x.put("instruction",String.valueOf(getInstructionAt(r.getFromAddress())));return x;}
 public void run()throws Exception{
  String[]args=getScriptArgs();out=Paths.get(args[0]);Files.createDirectories(out);boolean oct=args[1].equals("october");
  Map<String,Object> meta=new LinkedHashMap<>();meta.put("executable_sha256",currentProgram.getExecutableSHA256());meta.put("image_base",hx(currentProgram.getImageBase()));meta.put("language",currentProgram.getLanguageID().toString());meta.put("compiler",currentProgram.getCompilerSpec().getCompilerSpecID().toString());meta.put("functions",currentProgram.getFunctionManager().getFunctionCount());meta.put("analysis_timeout",analysisTimeoutOccurred());
  Options o=currentProgram.getOptions("Analyzers"); Map<String,String>opts=new LinkedHashMap<>();for(String n:o.getOptionNames())opts.put(n,String.valueOf(o.getObject(n,null)));meta.put("options",opts);write("meta.json",meta);
  long[] addresses=oct?new long[]{0x5a8d40L,0x4371e0L,0x5bc6d0L,0x97ac70L,0x97ac90L,0x5bbff0L}:new long[]{0x61fe80L,0x439bb0L,0x635c20L,0xb0a570L,0xb0a590L,0x6342e0L};
  DecompInterface di=new DecompInterface();di.openProgram(currentProgram);
  List<Object>funcs=new ArrayList<>();
  for(long a:addresses){Address ad=toAddr(a);Function f=getFunctionContaining(ad);Map<String,Object> m=new LinkedHashMap<>();m.put("requested",hx(ad));m.put("entry",f==null?null:hx(f.getEntryPoint()));
   if(f!=null){m.put("name",f.getName());m.put("signature",f.getSignature().toString());m.put("body",f.getBody().toString());List<Object>ins=new ArrayList<>();InstructionIterator ii=currentProgram.getListing().getInstructions(f.getBody(),true);while(ii.hasNext()){Instruction i=ii.next();ins.add(Map.of("address",hx(i.getAddress()),"asm",i.toString()));}m.put("instructions",ins);DecompileResults d=di.decompileFunction(f,90,monitor);m.put("decompile_success",d.decompileCompleted());m.put("decompile_error",d.getErrorMessage());if(d.decompileCompleted())m.put("c",d.getDecompiledFunction().getC());}
   funcs.add(m);
  }write("anchors.json",funcs);
  long[] targets=oct?new long[]{0xe5371cL,0x4371e0L,0x5bc6d0L,0xe43994L,0xe43982L,0xe41138L,0x97ac70L}:new long[]{0x122374cL,0x439bb0L,0x635c20L,0x120740eL,0x120740dL,0xb0a570L};Map<String,Object>refs=new LinkedHashMap<>();for(long t:targets){List<Object>rs=new ArrayList<>();for(Reference r:getReferencesTo(toAddr(t)))rs.add(ref(r));refs.put("0x"+Long.toHexString(t),rs);}write("references.json",refs);
  List<Object>names=new ArrayList<>();DataIterator data=currentProgram.getListing().getDefinedData(true);while(data.hasNext()){Data d=data.next();if(d.hasStringValue()){String value=String.valueOf(d.getValue());if(value.equals("NEW_GAME_PLUS_COUNT")||value.equals("BiomeMapLoad_KeepPlayer")||value.equals("SessionNumbersSetValue")||value.equals("SessionNumbersGetValue")){List<Object>rr=new ArrayList<>();for(Reference r:getReferencesTo(d.getAddress()))rr.add(ref(r));names.add(Map.of("address",hx(d.getAddress()),"value",value,"references",rr));}}}write("named_references.json",names);
  // Entry/body index and resolved direct call graph, no message contents.
  StringBuilder fs=new StringBuilder("entry\tname\tbody\tsignature\n"),cs=new StringBuilder("caller\tsite\ttarget\ttype\n");FunctionIterator fi=currentProgram.getFunctionManager().getFunctions(true);while(fi.hasNext()){Function f=fi.next();fs.append(hx(f.getEntryPoint())).append('\t').append(f.getName()).append('\t').append(f.getBody()).append('\t').append(f.getSignature()).append('\n');InstructionIterator ii=currentProgram.getListing().getInstructions(f.getBody(),true);while(ii.hasNext()){Instruction i=ii.next();for(Reference r:i.getReferencesFrom())if(r.getReferenceType().isCall())cs.append(hx(f.getEntryPoint())).append('\t').append(hx(i.getAddress())).append('\t').append(hx(r.getToAddress())).append('\t').append(r.getReferenceType()).append('\n');}}
  Files.writeString(out.resolve("functions.tsv"),fs.toString());Files.writeString(out.resolve("calls.tsv"),cs.toString());di.dispose();println("COUNTER_EXPORT_DONE "+out);
 }
}
