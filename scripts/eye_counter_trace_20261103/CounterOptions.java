// Static Noita puzzle placement trace. Run before Ghidra auto-analysis.
import ghidra.app.script.GhidraScript;
import ghidra.framework.options.Options;
public class CounterOptions extends GhidraScript {
 public void run() throws Exception {
  Options o=currentProgram.getOptions("Analyzers");
  for(String n:o.getOptionNames()) {
   if(n.equals("Decompiler Parameter ID") || n.equals("Windows x86 PE RTTI Analyzer")) {
    o.setBoolean(n,true);println("COUNTER_ENABLE "+n);
   }
  }
  println("COUNTER_ANALYZERS "+o.toString());
 }
}
