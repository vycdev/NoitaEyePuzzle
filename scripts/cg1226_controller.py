"""Owned controller, no external job submission or process intervention."""
from cg1226_controls import *
def main():
 from cg1226_death import freeze,controls,run_death
 freeze();build();controls();run_death()
 from cg1226_gate import queue
 queue()
if __name__=='__main__':main()
