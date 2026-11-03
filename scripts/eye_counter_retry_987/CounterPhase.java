// Separate saved-project analyzer phases for the static Noita puzzle audit.
import ghidra.app.script.GhidraScript;
import ghidra.framework.options.*;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
public class CounterPhase extends GhidraScript {
 public void run() throws Exception {
  String phase=getScriptArgs()[0];Options o=currentProgram.getOptions("Analyzers");
  Set<String> enable=new LinkedHashSet<>();
  if(phase.equals("rtti"))enable.add("Windows x86 PE RTTI Analyzer");
  if(phase.equals("functions"))enable.addAll(Arrays.asList("Disassemble Entry Points","Function Start Pre Search","Function Start Search","Function Start Search After Code","Function Start Search After Data","Call-Fixup Installer","Shared Return Calls","Subroutine References","Non-Returning Functions - Discovered","Non-Returning Functions - Known"));
  if(phase.equals("references"))enable.addAll(Arrays.asList("Data Reference","Reference","Stack","Scalar Operand References","Create Address Tables","ASCII Strings"));
  if(phase.equals("parameters"))enable.add("Decompiler Parameter ID");
  Map<String,Object> status=new LinkedHashMap<>();List<String> selected=new ArrayList<>();
  for(String n:o.getOptionNames()) {
   if(n.indexOf('.')<0 && o.getType(n)==OptionType.BOOLEAN_TYPE) {
    boolean on=enable.contains(n);o.setBoolean(n,on);status.put(n,on);if(on)selected.add(n);
   }
  }
  if(o.contains("Stack.Max Threads"))o.setInt("Stack.Max Threads",1);
  if(o.contains("x86 Constant Reference Analyzer.Max Threads"))o.setInt("x86 Constant Reference Analyzer.Max Threads",1);
  if(o.contains("Decompiler Parameter ID.Analysis Decompiler Timeout (sec)"))o.setInt("Decompiler Parameter ID.Analysis Decompiler Timeout (sec)",10);
  Map<String,Object> result=new LinkedHashMap<>();result.put("phase",phase);result.put("selected",selected);result.put("requested",enable);result.put("top_level_boolean_options",status);
  Files.writeString(Paths.get(getScriptArgs()[1]),new GsonBuilder().setPrettyPrinting().create().toJson(result)+"\n");
  println("RETRY_PHASE_ENABLED "+phase+" "+selected);
 }
}
