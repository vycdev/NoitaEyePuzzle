"""Deterministic narrow hooks; preserve all other production source bytes."""
from ls1101_common import *
def main():
 clock('stage1_build_before')
 src=(ROOT/'scripts/lb1097_solver.cpp').read_text()
 src=src.replace('lb1097_full.cpp','ls1101_full.cpp')
 src=src.replace(' bool propagate(){',' #include "ls1101_support.inc"\n bool propagate(){')
 src=src.replace('   }q.clear();head=0;return true;','   }q.clear();head=0;\n   if(!sharedsupport())return false;\n   if(!q.empty())return propagate();\n   return true;')
 src=src.replace('   int choice=-1,best=1000000;','   int choice=-1,best=1000000;\n   if(supportOn&&latentFirst)for(int c=0;c<(int)classInitial.size();c++){int n=pop(dom[CO+c]);if(n>1&&n<=3&&n<best){best=n;choice=CO+c;}}\n   if(choice>=0){earlyLatentBranches++;latentBranches++;}')
 src=src.replace('   for(int c=0;c<ns;c++){int n=pop(dom[I[c]]);','   for(int c=0;c<ns&&choice<CO;c++){int n=pop(dom[I[c]]);')
 # Above loop condition must not stop selecting ordinary naming variables.
 src=src.replace('   if(choice>=0)namingBranches++;','   if(choice>=0&&choice<CO)namingBranches++;')
 src=src.replace('start=chrono::steady_clock::now();buildlatent();','start=chrono::steady_clock::now();buildlatent();supportInit();')
 src=src.replace('   if(solved){f<<",\\"plaintext\\":[";', '   supportOutput(f);\n   if(solved){f<<",\\"plaintext\\":[";')
 (ROOT/'scripts/ls1101_solver.cpp').write_text(src)
 assert (ROOT/'scripts/ls1101_full.cpp').read_bytes()==(ROOT/'scripts/lb1097_full.cpp').read_bytes()
 cmd=['clang++','-O2','-std=c++17',str(ROOT/'scripts/ls1101_solver.cpp'),'-o',str(G/'solver')]
 subprocess.run(cmd,check=True)
 write(R/'BUILD1101.json',dict(passed=True,builds_waited_to_completion=True,binary=pin(G/'solver'),commands=[cmd],module=pin(ROOT/'scripts/ls1101_support.inc'),source=pin(ROOT/'scripts/ls1101_solver.cpp'),fulltext_source_byte_identical=True,cut_off='LS1101_CUT=0',arm_B='LS1101_ARM=B'))
 clock('stage1_build_checkpoint',binary=sha(G/'solver'))
if __name__=='__main__':main()
