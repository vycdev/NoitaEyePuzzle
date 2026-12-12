from pathlib import Path
import sys
sys.path[0] = str(Path(__file__).resolve().parents[1])
import switch
switch.configure()
switch.p.entry()
