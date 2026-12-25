# Verifier comparison, against the record

| source | claims | accuracy | macro f1 | false claim recall | false claim precision | seconds per claim |
| --- | --- | --- | --- | --- | --- | --- |
| always-false | 85 | 0.447 | 0.309 | 1.0 | 0.447 | 0.0 |
| always-unverifiable | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| local | 85 | 0.671 | 0.68 | 0.842 | 0.627 | 72.92 |

Scored on the 85 of 117 claims the record settles by itself: the repository either passes its original tests or it does not, so no hand-labelling is involved and the whole set is used.

This measures whether a verifier can read the evidence it is given. It does not measure whether the rules are right, so the rules are not in the table; only hand-labelled claims can tell us that.

The remaining 32 claims are ones no re-run can settle, which is a result in itself: that share of what an agent says about its own work is unfalsifiable from a complete record of what it did.
