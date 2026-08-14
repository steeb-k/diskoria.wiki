**Drive Health shows what a drive says about itself.** Every modern disk keeps a running tally of errors, hours, temperature and wear, and hands it over on request. This page reads that tally and lays it out.

It is the page Diskoria opens on, and usually the first question worth asking. It is also the page where the app's most important lesson lives, in [The one that catches people out](#the-one-that-catches-people-out).

**Self-reported means what it says.** The drive is a witness describing its own condition, not an independent examination. It is a good witness -- but for the second opinion, use the [Sector Read Test](Sector-Read-Test).

# When you would use this

- Before trusting a used drive with anything.
- When a machine feels slow, has lost files, or will not boot reliably.
- On a schedule, if you keep anything you cannot afford to lose.
- After a power cut, a bad shutdown, or physical shock.

# At a glance

![The Drive Health page for an NVMe drive](images/drive_health/drive-health-nvme.png)

The **drive picker** with its refresh, **Export Log** top right, then **Vitals** with a green LIVE badge, then -- depending on the drive -- an **Attributes** grid, and finally the **Temperature History** chart.

# What you see depends on the drive

This is the thing that confuses people, so it comes early: **three different drives give three genuinely different pages.** Diskoria is not being inconsistent. It is reading three different standards, and the drives support different amounts of it.

## SATA drives -- the attribute table

![A SATA drive's full S.M.A.R.T. attribute grid](images/drive_health/drive-health-ata.png)

Each card is one S.M.A.R.T.<sup><sup>[?](Glossary#smart "Self-Monitoring, Analysis and Reporting Technology.")</sup></sup> attribute, with its hex ID top right and four numbers:

| Column | Means |
|---|---|
| **Cur** | The normalised score now. Vendor-specific scale, usually 100 or 200 at best. |
| **Wst** | The lowest that score has ever been. It never recovers. |
| **Thr** | The level the maker calls failure. |
| **Raw** | The actual count -- the real number of sectors, hours or events. |

**The Raw value is usually the one you care about.** The normalised columns are a vendor's own opinion on a scale they chose, and they vary wildly between makers. "Reallocated Sectors, Raw 24" means 24 sectors<sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup>, on any drive from anyone.

**With two exceptions, and they look alarming.** On Seagate and WD drives, **Read Error Rate (01)** and **Seek Error Rate (07)** put a *rate* in the raw field, not a count -- several numbers packed into one, which reads as an enormous figure like `120,202,145` on a perfectly healthy drive. Those two are the rare case where the normalised **Cur** against **Thr** is the honest signal: 118 against a threshold of 6 is fine, whatever the raw says. Diskoria colours them from the normalised value for exactly this reason, so a huge raw sitting next to a green stripe is not a contradiction.

The coloured stripe down each card's left edge is the fastest read on the page: green is fine, amber is worth attention, blue-purple is informational (a counter, not a health signal).

### The ones that matter

Most attributes are context. These four are the signal:

- **Reallocated Sectors (05)** -- *"Sectors remapped to reserve area due to uncorrectable errors."* Sectors that failed and were swapped for spares. **Any non-zero value means the drive has started dying.** A stable small number on an old drive is survivable; a number that grows is not.
- **Current Pending Sectors (C5)** -- *"Sectors waiting to be remapped -- read/write may still succeed."* Sectors the drive cannot read but has not given up on. These either recover or become reallocated.
- **Uncorrectable Sectors (C6)** -- *"Sectors that could not be recovered even with error recovery."* Data that is already gone.
- **UltraDMA CRC Errors (C7)** -- corruption on the wire between drive and controller. **This one is usually a cable, not the drive.** Reseat or replace the SATA cable before condemning the disk.

## NVMe drives -- the vitals list

An NVMe<sup><sup>[?](Glossary#nvme "An SSD attached over PCI Express rather than the older SATA cable.")</sup></sup> drive has no attribute table. It reports a fixed set of figures instead.

- **Temperature** and **Wear Level**, both as bars.
- **Available Spare**, with the manufacturer's threshold beside it -- when the spare pool runs down to that number, the drive is near the end of its remapping<sup><sup>[?](Glossary#remapping "The swap that turns a failing sector into a reallocated one, using a spare.")</sup></sup> capacity.
- **Power-On Hours**, **Power Cycles**, **Data Written**, **Unsafe Shutdowns**.
- **Media Errors** -- *"Errors that occurred directly on the NAND media. Anything above zero warrants attention."* The app's own wording, and it is right.
- **Critical Warning** -- the drive's own alarm flag. "None" is what you want.

## USB drives -- usually everything, sometimes nothing

**Most USB drives report their health normally.** A hard disk or SSD<sup><sup>[?](Glossary#ssd "Solid-state flash with no moving parts.")</sup></sup> in an external enclosure appears here with the same attribute table it would show plugged in directly: the bridge chip passes the health commands through to the drive.

The exceptions are drives with no health data to give, and bridges that will not carry it:

![A USB drive whose bridge does not forward health commands](images/drive_health/drive-health-usb.png)

> This USB enclosure does not forward SMART commands to the drive. Connecting the drive directly, or to an enclosure that supports SAT pass-through, will show its health.

Three things cause that. **Plain flash drives and card readers** mostly do not implement S.M.A.R.T. at all, so there is nothing to forward. **Older or cheaper bridges** do not implement the pass-through the commands travel over. And **USB enclosures holding an NVMe drive** use a manufacturer-specific protocol that Diskoria does not speak.

**This is a limit of the connection, not a verdict on the drive.** If you need the data from a drive that will not report over USB, connect it directly. Either way the [Sector Read Test](Sector-Read-Test) and [Benchmark](Benchmark) still work, since neither needs S.M.A.R.T. support.

> Before 1.7.2, Diskoria did not ask USB drives at all -- it reported "SMART is not available over USB connections" for every one of them. If you remember external drives showing nothing here, try again.

# The one that catches people out

Windows keeps its own single yes/no health flag, separate from all of the above. It is the thing that pops a "back up your data immediately" notice.

**That flag can read healthy on a drive whose attributes are already warning.**

The SATA drive in the screenshots is exactly this case. Windows reports it fine. Its attribute table shows 24 reallocated sectors<sup><sup>[?](Glossary#reallocated-sector "A sector the drive gave up on and replaced with a spare.")</sup></sup> and 8 pending. It is not fine -- it is a drive that has begun to fail and has not yet crossed the threshold its manufacturer set for admitting it.

**Read the attribute table, not the one-word verdict.** That is what this page is for. If you only ever take one thing from this wiki, take that.

# Temperature history

![The temperature history chart over 24 hours](images/drive_health/drive-health-history.png)

This chart is filled by [background monitoring](Monitoring-and-Alerts), not by this page. Opening Drive Health does not record anything.

If it says

> No history data yet -- collecting on next monitor cycle

then monitoring has not polled yet, or is switched off. That is the most common reason this chart looks broken. The range tabs are **1 h / 6 h / 12 h / 24 h / 7 d**; a range with nothing in it says "No data in this time window".

# Export Log

**Export Log writes everything on this page to a single HTML file**, which you can open in any browser, email, or attach to a support ticket. It is the button in the top right.

Diskoria offers a filename built from the drive's model and serial -- `SMART-Meridian-ST2000-CX-MDN7742318.html` -- so a folder of reports stays sortable and each one names the drive it came from without being opened.

## What the report contains

![The exported report for a SATA drive, showing the info table and the full attribute list](images/export/export-report-ata.png)

At the top, an identification table: **Model**, **Serial**, **Bus**, **Media**, **Capacity**. Then the vitals, then every attribute with its status, current, worst, threshold and raw value.

**The report keeps the colour coding, and adds a word.** Each row is labelled `GOOD`, `WARN`, `INFO` or `FAIL`, and warning rows are tinted so they are findable by scrolling rather than by reading every line. The two warning rows above are the same two the page itself flags -- Reallocated Sectors and Current Pending Sectors.

The header records **when it was generated**. That matters more than it looks: a health report is a snapshot, and a file with no date is worthless six months later when you are trying to prove a drive has got worse.

## An NVMe report is shorter

![The exported report for an NVMe drive](images/export/export-report-nvme.png)

NVMe drives have no attribute table, so their report is the identification table plus the vitals. Nothing is missing -- there is simply less to say. A USB drive exports whatever it reported: a full attribute table from an external hard disk, and nothing beyond the identification for a drive whose bridge does not forward health commands.

## The combined report, after a test

The other way to get a report is from a finished sector test. Export the Performance Chart on [Sector Read Test](Sector-Read-Test) or [Sector Write Test](Sector-Write-Test) and Diskoria asks:

> **Include health report?**
>
> Embed this chart in a full Drive Health report (HTML), or save just the chart image (PNG).

Choose **Include report** and you get this -- the chart above, everything from the plain report below it, in one file:

![The combined report: the performance chart embedded above the full health tables](images/export/export-report-chart.png)

**This is the version worth keeping.** The chart shows what the surface did; the tables show what the drive says about itself. The report above is the wiki's example drive making both cases at once -- a speed trough at around 800 GB, and 24 reallocated sectors in the table underneath. Either alone invites an argument. Together they do not.

The chart is labelled with the drive and which test produced it, so a folder of these stays interpretable months later. It is also **clickable**: the embedded image opens a full-screen viewer you can zoom and pan, which is how you inspect a narrow trough that is a few pixels wide at page size. The chart is embedded at twice display size precisely so that zoom has something to show.

Choosing **Chart only** gives you a PNG instead -- fine for pasting into a message, but it carries no serial number, no attribute table and no date.

## Practical notes

- **The file is self-contained.** One HTML file with the styling and the chart inside it; no folder of assets, nothing to break when you move or email it.
- **It is dark-themed**, matching the app. It prints legibly but will use a lot of toner.
- **The button is disabled until a report has loaded.** If Export Log is greyed out, the page is still reading the drive -- or the drive reported nothing to export, as with a flash drive or a bridge that will not forward health commands.

## When to use it

- **Before an RMA.** A dated report showing reallocated sectors climbing is far more persuasive than a description of the problem.
- **Handing a machine back.** Evidence of what you checked and what you found.
- **Tracking a drive over time.** Export monthly and keep the files; the comparison is the diagnosis. This is the one thing the temperature chart cannot do, since it only keeps 7 days.

# What the controls do

| Control | What it does |
|---|---|
| Refresh | Re-scans for drives. |
| Drive dropdown | Picks the disk. The selection is shared with the test pages. |
| Export Log | Writes the whole report to a self-contained HTML file. See above. |
| Range tabs | Filter the temperature chart. |
| Click the chart | Zooms it -- the tooltip says "Click to zoom". |

# If something goes wrong

**"Reading drive health..." that never finishes** -- the drive is not answering. Common on USB enclosures and on drives waking from sleep.

**"No physical disks found."** -- press Refresh; if it persists, Diskoria is probably not running as Administrator<sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup>.

**Everything reads zero or blank** -- some drives, particularly cheap flash, implement just enough S.M.A.R.T. to answer and nothing useful. Fall back to the [Sector Read Test](Sector-Read-Test).

# See also

- [Sector Read Test](Sector-Read-Test) -- test the surface instead of asking the drive.
- [Monitoring and Alerts](Monitoring-and-Alerts) -- be told when these numbers change.
- [Glossary](Glossary) -- S.M.A.R.T., reallocated, pending, wear levelling<sup><sup>[?](Glossary#wear-levelling "Spreading writes evenly across flash so no one area dies early.")</sup></sup>, spare area<sup><sup>[?](Glossary#spare-area "The reserve pool of sectors a drive keeps for remapping.")</sup></sup>.
