# Incident and recovery receipt

The initial v2 eight-body run completed and produced controls where the requested m=30 cases had only 26 plaintext symbols, because the generator alphabet was A-Z. Those original outputs are retained as the v2 controls and report. A later corrected regeneration was started in v2 after detecting the defect; it was interrupted before it completed. During that attempt, the current controls/report paths were overwritten, then restored from the preserved initial artifacts. The runner was reconstructed from the original-generation recipe.

The restored v2 artifacts match the hashes already recorded in EXECUTION_POSTHOC.json: controls.json SHA-256 FF13593EB0FADB214EB0B8574B236355A4B94B0B247916CDF1119B76DB927BAC; REPORT.json SHA-256 3ED5C71C68B964541336946E02AF68A890456FE4D6B3346D1033062CEFA31160; run_controls.py SHA-256 21E25DC84605B73F93E1822EC012BC77C5D9CF6D96639B4B6524559D2EF73A8F. The corrected attempt's intermediate freeze and interruption records are also retained in this directory. v2 is not a valid m=30 calibration; see ERRATUM.md.

The corrected controls are being generated in the fresh v3 directory. v3 pins its own runner and upstream exprs source before generation, and prevalidates every case and menu assertion before beginning graph calculation.
