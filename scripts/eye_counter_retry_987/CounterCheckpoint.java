// Export partial state after every phase; no full decompilation is committed.
import ghidra.app.util.headless.HeadlessScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.address.*;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
public class CounterCheckpoint extends HeadlessScript {
 String hx(Address a){return "0x"+a.toString();}
 public void run()throws Exception {
  Map<String,Object> m=new LinkedHashMap<>();m.put("phase",getScriptArgs()[0]);m.put("sha256",currentProgram.getExecutableSHA256());m.put("functions",currentProgram.getFunctionManager().getFunctionCount());m.put("instructions",currentProgram.getListing().getNumInstructions());m.put("analysis_timeout",analysisTimeoutOccurred());
  List<Object> names=new ArrayList<>();SymbolIterator si=currentProgram.getSymbolTable().getAllSymbols(true);
  while(si.hasNext()){Symbol s=si.next();String n=s.getName();if(n.contains("Game")||n.contains("vftable")||n.contains("RTTI"))names.add(Map.of("address",hx(s.getAddress()),"name",s.getName(true),"type",s.getSymbolType().toString()));}
  m.put("Game_RTTI_vtable_symbols",names);
  Map<String,String> opts=new LinkedHashMap<>();ghidra.framework.options.Options oo=currentProgram.getOptions("Analyzers");for(String n:oo.getOptionNames())opts.put(n,String.valueOf(oo.getObject(n,null)));m.put("analyzer_options",opts);
  long[] anchors={0x5a8d40L,0x4371e0L,0x5bc6d0L,0x97ac70L,0x97ac90L,0x5bbff0L};List<Object> a=new ArrayList<>();
  for(long v:anchors){Address ad=toAddr(v);Function f=getFunctionContaining(ad);Map<String,Object> r=new LinkedHashMap<>();r.put("requested",hx(ad));r.put("function",f==null?null:hx(f.getEntryPoint()));r.put("name",f==null?null:f.getName(true));r.put("instruction",String.valueOf(getInstructionAt(ad)));a.add(r);}m.put("anchor_functions",a);
  long[] globals={0xe5371cL,0xe43994L,0xe43982L,0xe41138L};Map<String,Object> refs=new LinkedHashMap<>();
  for(long v:globals){List<Object> rr=new ArrayList<>();for(Reference r:getReferencesTo(toAddr(v))){Function f=getFunctionContaining(r.getFromAddress());rr.add(Map.of("from",hx(r.getFromAddress()),"type",r.getReferenceType().toString(),"function",f==null?"UNKNOWN":hx(f.getEntryPoint())));}refs.put("0x"+Long.toHexString(v),rr);}m.put("anchor_global_refs",refs);
  List<Object> sites=new ArrayList<>();for(long v:new long[]{0x5bc846L,0x5a8dc0L,0x5a8dc7L,0x97ac70L,0x97ac77L,0x97ae03L,0x97aea0L}){Address ad=toAddr(v);Instruction in=getInstructionAt(ad);Function f=getFunctionContaining(ad);Map<String,Object> r=new LinkedHashMap<>();r.put("address",hx(ad));r.put("instruction",String.valueOf(in));r.put("function",f==null?null:hx(f.getEntryPoint()));sites.add(r);}m.put("anchor_sites",sites);
  List<Object> bindings=new ArrayList<>();DataIterator data=currentProgram.getListing().getDefinedData(true);while(data.hasNext()){Data d=data.next();if(d.hasStringValue()){String value=String.valueOf(d.getValue());if(value.equals("NEW_GAME_PLUS_COUNT")||value.equals("BiomeMapLoad_KeepPlayer")){List<Object> rr=new ArrayList<>();for(Reference r:getReferencesTo(d.getAddress())){Function f=getFunctionContaining(r.getFromAddress());rr.add(Map.of("from",hx(r.getFromAddress()),"function",f==null?"UNKNOWN":hx(f.getEntryPoint())));}bindings.add(Map.of("address",hx(d.getAddress()),"text",value,"references",rr));}}}m.put("named_anchor_bindings",bindings);
  Files.writeString(Paths.get(getScriptArgs()[1]),new GsonBuilder().setPrettyPrinting().create().toJson(m)+"\n");println("RETRY_CHECKPOINT "+getScriptArgs()[0]+" functions="+m.get("functions"));
 }
}
