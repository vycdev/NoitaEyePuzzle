// Explicit observational layout for decompiler propagation, not an RTTI identity claim.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.SourceType;
public class CounterType extends GhidraScript {
 public void run()throws Exception{
  boolean oct=getScriptArgs()[1].equals("october");long getter=oct?0x4371e0L:0x439bb0L;long ctor=oct?0x5bc6d0L:0x635c20L;int size=oct?0x198:0xc4;int off=oct?0xb8:0xc0;
  StructureDataType s=new StructureDataType("Game_PuzzleTrace_observed",size);s.replaceAtOffset(0,UnsignedIntegerDataType.dataType,4,"tick_observed",null);s.replaceAtOffset(off,IntegerDataType.dataType,4,"placement_suppression_signed",null);
  DataType t=currentProgram.getDataTypeManager().addDataType(s,DataTypeConflictHandler.REPLACE_HANDLER);DataType ptr=new PointerDataType(t,4,currentProgram.getDataTypeManager());Function g=getFunctionAt(toAddr(getter));g.setReturnType(ptr,SourceType.USER_DEFINED);Function c=getFunctionAt(toAddr(ctor));c.setReturnType(ptr,SourceType.USER_DEFINED);
  for(Parameter p:c.getParameters())if(p.getRegister()!=null&&p.getRegister().getName().equalsIgnoreCase("ECX"))try{p.setDataType(ptr,SourceType.USER_DEFINED);}catch(Exception e){println("COUNTER_TYPE_CTOR_PARAMETER_UNCHANGED "+e.getMessage());}
  println("COUNTER_TYPE "+t+"; this is an observed layout, not a recovered class name");
 }
}
