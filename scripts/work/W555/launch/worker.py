import sys
from pathlib import Path
sys.path[0] = str(Path(__file__).resolve().parents[1])
import trial
trial.entry()
