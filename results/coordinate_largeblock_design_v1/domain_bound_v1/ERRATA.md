# Erratum: frozen v1 domain bound is unsound

After the v1 synthetic run, inspection found that `domain_lower_bound` removed mandatory labels from each unresolved domain but did not first discard domains that already intersected mandatory support. Such a domain is already hit by the mandatory codebook and must contribute no extra requirement. Subtracting mandatory labels and then packing the residual can incorrectly raise the lower bound.

The frozen v1 source/menu/control pins and results are preserved unchanged for auditability. Its large-width outcomes were all `CAPPED_UNKNOWN`; no exclusion or positive witness was reported. Its pruning counts and any claim of search exactness are not relied upon. The corrected filtering is in the separately pinned `domain_bound_v2` source, with an exhaustive tiny-prefix lower-bound audit.
