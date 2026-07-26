**The Sector Read Test reads every sector<sup><sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup></sup> on a drive and reports which ones are unreadable or slow.** It writes nothing, so it is safe to run on a drive with data on it, and safe to stop at any point.

This is the page for "is this disk physically sound". [Drive Health](Drive-Health) asks the drive what it thinks of itself; this page goes and checks.

A full scan takes a long time -- hours on a large spinning disk -- and you can keep using the machine while it runs.

# When you would use this

- A drive that is slow, clicking, or dropping out of Explorer.
- A used or second-hand drive you are about to trust with something.
- Confirming a suspicion that [Drive Health](Drive-Health) raised: reallocated sectors<sup><sup><sup>[?](Glossary#reallocated-sector "A sector the drive gave up on and replaced with a spare.")</sup></sup></sup> climbing, or a pending-sector count above zero.
- After a power cut, a bad shutdown, or a drop.

# At a glance

![The Sector Read Test page before a run](images/sector_read/sector-read-page.png)

From the top: the **drive picker** with its refresh button, the **drive info card**, the **Start Test** button, the **Sector Map / Performance Chart** tabs, and -- once a run starts -- a **progress card** with the counters.

# Step by step

1. **Pick the drive** from the dropdown. The chips show its size, media type and connection.
2. **Press Start Test.** There is no confirmation, because nothing is being changed.
3. **Watch the map fill.** Left to right, top to bottom, one cell per block.
4. **Read the result** when the overlay appears.

# The Sector Map

This is the centrepiece of the page, and it repays learning to read.

![A scan about two thirds through, with a damaged region visible](images/sector_read/sector-read-heatmap.png)

| Colour | Legend says | Means |
|---|---|---|
| Grey | **Not scanned** | Not reached yet |
| Green | **Good (heat)** | Read fine. Darker green took longer. |
| Amber | **Slow (>=200 ms)** | Read succeeded but took at least 200 ms |
| Red | **Bad / error** | Would not read at all |

**The green shades are a heat map<sup><sup><sup>[?](Glossary#heat-map "The coloured grid on the sector pages.")</sup></sup></sup>, and the scale is relative.** Diskoria calibrates the ramp against the fastest and slowest *good* blocks on this run, so darker green means "slower than the rest of this drive", not "slower than some absolute standard". That makes the shading useful for spotting a region that is dragging, and useless for comparing two different drives.

## Reading the shape

The picture above is what a drive with a damaged region looks like: a **contiguous band** of amber with red scattered through it, clean green either side. That is a physical area of the disk in trouble.

Compare that with **scattered single amber cells** spread across the whole map. Those are usually not the drive at all -- they are the scan being interrupted by other activity on the machine. One amber cell in an otherwise green map is noise. A band is a finding.

## Watching it happen

![A scan filling the map from start to finish, with the damaged region appearing part-way through](images/anim/sector-read-scan.gif)

The map fills left to right, top to bottom. The damaged region does not announce itself -- it simply arrives as the scan reaches that part of the disk, which is why watching a scan is more informative than checking back at the end.

# The Performance Chart

The same scan, plotted as read speed against position on the disk.

![The Performance Chart tab, showing the speed trough at the damaged region](images/sector_read/sector-read-chart.png)

The axes are **Position (GB)** across and **MB/s** up. A healthy spinning disk slopes gently downward from left to right -- the outer tracks pass the head faster than the inner ones, so this slope is normal and not a fault. An SSD<sup><sup><sup>[?](Glossary#ssd "Solid-state flash with no moving parts.")</sup></sup></sup> is roughly flat.

**A trough is the same bad region the map shows, seen another way.** When the drive hits sectors it has to retry, throughput<sup><sup><sup>[?](Glossary#throughput "How much data moves per second -- MB/s, which is what Benchmark reports.")</sup></sup></sup> collapses.

The X axis spans the whole drive even when only part has been scanned, so the gap on the right tells you how much is left.

## Exporting the chart

The small button in the chart's corner exports it. Diskoria asks:

> **Include health report?**
>
> Embed this chart in a full Drive Health report (HTML), or save just the chart image (PNG).

**Choose "Include report".** You get one self-contained HTML file with this chart embedded above the drive's full health tables -- what the surface did and what the drive says about itself, in a single dated document. See [the combined report on Drive Health](Drive-Health#the-combined-report-after-a-test) for what it looks like.

"Chart only" gives you a PNG. Convenient for pasting into a message, but it carries no serial number, no attribute table and no date -- so it is evidence of very little on its own.

# What the controls do

| Control | What it does |
|---|---|
| Refresh | Re-scans for drives. Greys out and dims while it works. |
| Drive dropdown | Picks the physical disk. Two rows: name, then size/media/bus chips. |
| Start Test | Begins the scan immediately -- no confirmation, nothing is written. |
| Stop Test | Aborts, after a confirmation. Nothing is harmed by stopping. |
| Sector Map / Performance Chart | Two views of the same run; switch freely mid-scan. |

**The reflex this app rewards: when something is greyed out, hover it and read why.** Here it will be

> This drive is being tested in another window.

because only one test runs per physical drive across all open windows.

# What happens next

When the scan finishes, the window dims and one word is stamped across it.

![The PASS overlay after a clean scan](images/sector_read/sector-read-result-pass.png)

- **PASS** -- every block read cleanly. "Press any key to continue."
- **WARN** -- slow blocks<sup><sup><sup>[?](Glossary#slow-block "A block that read successfully but took at least 200 ms.")</sup></sup></sup>, no failures. "Slow blocks were found -- see the Performance Chart tab."
- **FAIL** -- at least one block would not read.

![A FAIL, raised mid-scan](images/sector_read/sector-read-result-fail.png)

**A FAIL appears the moment the first bad block is found, not at the end.** That is why it adds "(Test has not been stopped.)" -- the scan is still running behind the overlay, and dismissing it does not stop anything.

You can turn the overlay off in [Settings](Settings) with **"Show PASS / WARN / FAIL result overlay"**. The test still runs and the map still shows the outcome; you just do not get the big word.

# Stopping early

> **Stop sector test?**
>
> The scan will be aborted. Progress on the map reflects reads so far.

Nothing is harmed. The map keeps whatever it found up to that point.

# If something goes wrong

**"No physical disks found."** -- press Refresh. If it persists, Diskoria was probably not started with Administrator<sup><sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup></sup> rights.

**"Drive scan timed out. Click Refresh to try again."** -- Windows' storage service took longer than 12 seconds to answer. Usually a drive that is spinning up or a USB enclosure waking.

**"The drive was removed during the test. Test has been stopped."** -- the disk disappeared mid-scan. On USB this often means the enclosure dropped off the bus.

## The one worth knowing

**A clean pass does not mean a healthy drive.** It means every sector was readable *today*. A drive can read perfectly end to end while its reallocated-sector count climbs every week -- and that drive is failing, whatever this page says.

This is the failure mode that quietly reports success. Always cross-check the attribute table on [Drive Health](Drive-Health). If the two disagree, believe the worse one.

# See also

- [Drive Health](Drive-Health) -- what the drive reports about itself.
- [Sector Write Test](Sector-Write-Test) -- the destructive version, and when it is worth it.
- [Benchmark](Benchmark) -- how fast, rather than how sound.
- [Common Tasks](Common-Tasks) -- start here if you have a goal rather than a page.
