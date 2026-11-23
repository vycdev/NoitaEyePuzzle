# Practice and training source checks

[SOURCES.json](SOURCES.json) records raw and normalized hashes, catalog
entries and mirror URLs. Training used only its seven listed works. The
development and test assignments are disjoint by work identity and
normalized source hash. The test works were reserved before development
scoring and were not sampled until the freeze. Some authors recur across
distinct works, and the four Finnish test works share an author.

I checked the source declarations and seed provenance in these prior
protocols and receipts.

| Steps | Earlier works or provenance |
| --- | --- |
| 1635, 1641, 1645 | The step 1605 panel includes Gutenberg 75438 and 68923, and National Library of Finland records 403 and 317. |
| 1636 | The carried-forward practice starts are from step 1580. The run uses the fixed C1 assets. |
| 1637, 1643, 1644 | The step 1279 four-work panel uses Gutenberg 74791 and 74793, *Italialaisen tytär* and *Japanilainen kummitusjuttu*. The four were eligible for development only. |
| 1638, 1642 | The fresh plants use Gutenberg 1400 and 7000. The archived Finnish plant is the step 1605 Finnish panel work. |
| 1639 | Small exhaustive physical fixtures and previously committed relation receipts. |
| 1640 | Gutenberg 1400, 11940, 5186 and 7000. |

The 840-letter step 1642 parity source and archived practice case did not
contribute to model counts or threshold calibration. The unchanged stock
C1 comparison uses the previously built score tables at their historical
hashes.

The worker allowlist includes its one synthetic request, its output and
stream files, the two practice codecs, one trained count file, and the
pinned stock C1 tables and guard. The controller uses the source paths in
SOURCES, step 1642's named receipts, and the two pinned lane 1 archive
packet files. The evaluator kept the fresh answers in the ignored
`generated/poolselect1648/checker/` directory. The worker's open audit
excluded that directory. Grading read those files after the panel's
decisions were sealed.

Initial discovery listed results filenames recursively and searched
source and freeze manifests across results. That exceeded the repository's
named-path discovery rule. It did not access the private fixture or
archived answer files. Later reads used named files and directories.
