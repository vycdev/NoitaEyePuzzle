// Independent Sleigh instruction/p-code check for every supplied candidate site.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.app.util.PseudoDisassembler;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
public class CounterRaw extends GhidraScript {
 public void run()throws Exception {
  Gson g=new Gson();int count=0;try(java.io.BufferedWriter w=Files.newBufferedWriter(Paths.get(getScriptArgs()[1]))){
   for(String l:Files.readAllLines(Paths.get(getScriptArgs()[0]))){if(l.isBlank())continue;long v=Long.decode(l.strip());var a=toAddr(v);Instruction i=getInstructionAt(a);Function f=getFunctionContaining(a);Map<String,Object> r=new LinkedHashMap<>();r.put("address","0x"+a);r.put("function",f==null?null:"0x"+f.getEntryPoint());r.put("instruction",i==null?null:i.toString());
    r.put("listed_instruction",i!=null);
    if(i!=null){r.put("bytes",HexFormat.of().formatHex(i.getBytes()));List<String> p=new ArrayList<>();for(PcodeOp op:i.getPcode())p.add(op.toString());r.put("raw_pcode",p);}else{try{var pi=new PseudoDisassembler(currentProgram).disassemble(a);r.put("instruction",pi.toString());r.put("bytes",HexFormat.of().formatHex(pi.getBytes()));r.put("pseudo_only",true);List<String> p=new ArrayList<>();for(PcodeOp op:pi.getPcode())p.add(op.toString());r.put("raw_pcode",p);}catch(Exception e){r.put("pseudo_error",e.toString());}}w.write(g.toJson(r));w.newLine();count++;
   }
  }println("RETRY_RAW_DONE "+count);
 }
}
