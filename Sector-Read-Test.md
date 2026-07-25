**The Sector Read Test reads every sector on a drive and reports which ones are unreadable or slow.** It does not write anything, so it is safe to run on a drive with data on it. It is the page to use when you want to know whether a disk is physically sound.

<!-- TODO: lead. Subtitle is "Read-only scan -- checks every sector for errors". Say read-only plainly, because the neighbouring page is not. Say it takes a long time on a large drive and can run while you use the machine. -->

# When you would use this

<!-- TODO: a drive that is slow, clicking, or dropping out; a used or second-hand drive you are about to trust; confirming a suspicion that Drive Health raised. Link Drive Health for "what does the drive say about itself" versus this page's "what does the surface actually do". -->

# At a glance

<!-- IMAGE: sector-read/page.png -- the whole page, numbered callouts -->

<!-- TODO: name the regions: drive picker with Refresh, the drive info card (Drive Letters / Partition Style / Drive Health), Start Test, the Sector Map / Performance Chart tabs, PROGRESS with percentage, and the counters. -->

# Step by step

<!-- TODO: 1. pick the drive. 2. Start Test. 3. watch the map fill. 4. read the result. No confirmation dialog -- nothing is being changed. -->

# The Sector Map

<!-- IMAGE: sector-read/heatmap.png -->

<!-- TODO: this is the centrepiece. Explain the legend verbatim: "Not scanned", "Good (heat)", "Slow (>=200 ms)", "Bad / error". The green shades are a HEAT ramp -- darker green means the read took longer relative to the rest of THIS drive, so the scale is calibrated per run and not comparable between drives. Amber is a block at or over 200 ms. Red is a block that would not read at all. -->

<!-- TODO: teach the shape. A band of amber and red in one region means a damaged area, not scattered noise. Scattered single amber cells on a busy machine usually mean the drive was interrupted, not that it is failing. -->

<!-- ANIMATION: sector-read/scan.gif -- the map filling, showing the bad region appearing -->

# The Performance Chart

<!-- IMAGE: sector-read/chart.png -->

<!-- TODO: the same scan seen as speed against position. Axes are "Position (GB)" and MB/s. A healthy spinning disk slopes gently down from the outer tracks inward; a trough is the same bad region the map shows. The X axis spans the whole drive even when only part is scanned, so you can see how much is left. -->

<!-- TODO: the export button on the chart -- quote "Include health report?" and "Embed this chart in a full Drive Health report (HTML), or save just the chart image (PNG)." -->

# What the controls do

<!-- TODO: table: Refresh (greys out while it works), the two-row drive dropdown and its chips, Start Test / Stop Test, the two tabs. -->

<!-- TODO: the greyed-drive reflex again -- "This drive is being tested in another window." -->

# What happens next

<!-- TODO: the result overlay. PASS, WARN ("Slow blocks were found -- see the Performance Chart tab."), FAIL ("(Test has not been stopped.)"). Note it can be turned off in Settings: "Show PASS / WARN / FAIL result overlay". -->

<!-- IMAGE: sector-read/result-pass.png -->
<!-- IMAGE: sector-read/result-fail.png -->

# Stopping early

<!-- TODO: quote "Stop sector test?" and "The scan will be aborted. Progress on the map reflects reads so far." Nothing is harmed by stopping. -->

# If something goes wrong

<!-- TODO: "No physical disks found." / "Drive scan timed out. Click Refresh to try again." / "The drive was removed during the test. Test has been stopped." / needs Administrator. -->

<!-- TODO: THE IMPORTANT ONE -- a clean pass here does not mean a healthy drive. A read test only proves the sectors it read were readable today. Cross-check Drive Health: a drive with reallocated sectors climbing can read perfectly and still be dying. This is the failure mode that silently does nothing. -->

# See also

<!-- TODO: Drive Health, Sector Write Test, Benchmark, Glossary. -->
