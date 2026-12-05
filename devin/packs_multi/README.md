# Laser and Mohs coverage tests (D1)

Tests only. Forrest loads the laser and Mohs packs in `engine/`. Until `engine.evaluate(pack, event, record)` exists and handles a pack, its tests skip.

S01-S12 scenarios are strict; the rest are reported (`xfail(strict=False)`). Checks: S09 Mohs L4 with `script` = None, S29 laser script verbatim, S11 absent fields never trigger the vague floor, S27 stays L2, `rule_pack` provenance.
