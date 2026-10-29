# Reproduction

From the repository root, with the named source clones and the preserved ignored generated directory present, run:

```
/Users/vycdev/eyeloop/venv/bin/python results/tb3_fresh_shape_marginals_20261029/reproduce.py
```

The read-only command verifies all pre-draw pins and sealed packet/score hashes, rebuilds the primary table from the scores and independently scatters 32 packet decodes and recounts their lags. `study.py` holds the pre-frozen generation, precheck, aggregation and validation commands; its generation commands use exclusive output creation and should not be rerun over sealed files. Runtime copies, originals and nine source books are pinned separately. Source clones and the bulk runtime must remain available to repeat the complete seed replay. The ignored bulk manifest contains sizes and hashes. The precheck and pilot use historical packets only; no Eye input files are required.
