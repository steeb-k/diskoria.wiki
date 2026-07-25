**Start here if you have a goal rather than a page in mind.** Each task below says which page to open, what to do, and how to read the answer.

<!-- TODO: lead. Keep it goal-first: the reader has a worry, not a feature request. -->

# Is my drive dying?

<!-- TODO: the flagship task. Open Drive Health -> read the attribute table or NVMe vitals -> then run a Sector Read Test to check the surface independently. Say why BOTH: the drive's own report and the surface test can disagree, and the disagreement is the useful part. Give the reader a plain verdict rubric at the end. -->

# I bought a used drive -- can I trust it?

<!-- TODO: Power-On Hours and Power Cycles first (is it as young as the seller said?), then reallocated and pending sectors, then a full Sector Read Test, then optionally a Sector Write Test if the drive is empty and you want to be thorough. Warn that a wiped drive's SMART history is NOT wiped -- the hours and error counts survive, which is exactly why this works. -->

# Why is this disk so slow?

<!-- TODO: Benchmark first for the four numbers, then compare against what the drive should do. Then the things that are not the drive: USB enclosure and cable, nearly-full volume, thermal throttling (check the temperature on Drive Health), and a failing drive retrying reads (check the Performance Chart on Sector Read Test for a trough). -->

# I want to be told if a drive starts failing

<!-- TODO: Settings -> enable background monitoring, set thresholds, use "Test notifications" to prove toasts work on this machine, then leave Diskoria closed to the tray. Cross-link Monitoring and Alerts and Tray and Flyout. -->

# I want to wipe a drive and prove it still works

<!-- TODO: Sector Write Test. Lead with the destruction. Say it both erases and verifies in one pass, which is why it is the right tool when you are disposing of or repurposing a disk AND want to know whether it is worth keeping. -->

# I want a record of a drive's health

<!-- TODO: Export Log on Drive Health (HTML), and the performance chart export from a sector test, including the "Include health report?" option that combines them. Useful for an RMA or for handing a machine back to a client. -->

# My drive is not listed

<!-- TODO: Refresh; Administrator; USB enclosures that do not pass SMART through; drives with no mounted volume (they appear for sector tests but not for Benchmark). -->

# See also

<!-- TODO: every page, grouped. -->
