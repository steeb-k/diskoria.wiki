**Start here if you have a goal rather than a page in mind.** Each task says which page to open, what to do, and how to read the answer.

# Is my drive dying?

The flagship question, and it takes two pages, because either one alone can be wrong.

**1. Open [Drive Health](Drive-Health) and read the attributes.** On a SATA drive look at Reallocated Sectors (05), Current Pending Sectors (C5) and Uncorrectable Sectors (C6). On an NVMe<sup><sup><sup>[?](Glossary#nvme "An SSD attached over PCI Express rather than the older SATA cable.")</sup></sup></sup> drive look at Media Errors, Available Spare and Critical Warning.

**2. Run a [Sector Read Test](Sector-Read-Test).** It reads every sector<sup><sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup></sup> and shows you what the surface actually does. It is safe on a drive with data on it.

**Then read the two together:**

| Health says | Scan says | Verdict |
|---|---|---|
| Clean | Clean | The drive is fine. |
| Reallocated or pending sectors | Clean | **Believe the health data.** The drive is deteriorating and has hidden it by remapping. Replace it on your own schedule. |
| Clean | Bad or slow blocks | Something is wrong that the drive has not accounted for -- a cable, a controller, or an enclosure. Retest on a different connection before condemning the drive. |
| Reallocated or pending sectors | Bad or slow blocks | **Get your data off now.** |

**When they disagree, believe the worse one.** Neither page is lying; they measure different things.

# I bought a used drive -- can I trust it?

**Check the age first.** On [Drive Health](Drive-Health), Power-On Hours and Power Cycles. A drive advertised as barely used with 40,000 hours on it has been running for over four years.

**A wipe does not reset any of this.** Whoever sold it can format the drive as many times as they like -- the hours and the error counts live in the drive's own firmware and survive. That is exactly why this check works.

**Then the error counts**, then a full [Sector Read Test](Sector-Read-Test).

If it is empty and you want to be thorough, a [Sector Write Test](Sector-Write-Test) both proves every sector can hold data and forces the drive to deal with any doubtful ones. Only do this on a drive whose contents you do not want.

# Why is this disk so slow?

**Start with [Benchmark](Benchmark)** for the four numbers, and pay attention to the **random 4K<sup><sup><sup>[?](Glossary#4k "The size of those small accesses -- 4096 bytes.")</sup></sup></sup>** figures rather than the sequential ones -- random is what day-to-day responsiveness is made of.

If the numbers are poor, work through the things that are not the drive:

- **The connection.** A fast drive in a slow USB enclosure reports the enclosure's speed.
- **Free space.** A nearly-full SSD<sup><sup><sup>[?](Glossary#ssd "Solid-state flash with no moving parts.")</sup></sup></sup> is measurably slower.
- **Heat.** Check the temperature on [Drive Health](Drive-Health) right after a run; a hot NVMe throttles.
- **A failing drive.** Run a [Sector Read Test](Sector-Read-Test) and look at the Performance Chart. A trough means the drive is retrying reads in that region.

# I want to be told if a drive starts failing

1. [Settings](Settings) -> **Enable background monitoring**.
2. Set the temperature and wear thresholds, or leave the defaults (60 degC, 70 degC, 90%).
3. Press **Test notifications** -> Warning, and confirm a notification actually appears. **Do not skip this.** Focus Assist silently eats notifications, and you do not want to find that out from a drive that died a month ago.
4. Turn on **Close to system tray<sup><sup><sup>[?](Glossary#notification-area "The icons by the clock, often called the system tray.")</sup></sup></sup>** so closing the window leaves monitoring running.

See [Monitoring and Alerts](Monitoring-and-Alerts) and [Tray and Flyout](Tray-and-Flyout).

# I want to wipe a drive and prove it still works

Use the [Sector Write Test](Sector-Write-Test). **It destroys everything on the drive.**

It is the right tool for disposing of or repurposing a disk, because it does both jobs at once: it overwrites every sector, and it verifies each one reads back correctly. You end with a drive that is empty and a report on whether it is worth keeping.

# I want a record of a drive's health

**[Drive Health](Drive-Health#export-log) -> Export Log** writes everything on the page -- identification, vitals and every attribute with its status -- to a single self-contained HTML file, named after the drive's model and serial and stamped with the date it was generated.

From a sector test, the chart's export button offers to combine both:

> Embed this chart in a full Drive Health report (HTML), or save just the chart image (PNG).

Useful for an RMA claim, or for handing a machine back to someone with evidence attached.

**For tracking a drive over time, export one every month and keep the files.** The comparison between two dated reports is the actual diagnosis -- a single report only ever shows you a moment. The temperature chart cannot do this for you, since it keeps 7 days.

# My drive is not listed

- Press **Refresh**.
- Confirm Diskoria is running as **Administrator<sup><sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup></sup>** -- it asks at launch.
- **USB enclosures** may hide the drive's identity. It should still appear for sector tests.
- **A disk with no mounted<sup><sup><sup>[?](Glossary#mounted "Windows has given a volume a drive letter, so you can reach it.")</sup></sup></sup> volume<sup><sup><sup>[?](Glossary#volume "A partition that has been formatted and can hold files.")</sup></sup></sup>** appears on the sector pages but not in [Benchmark](Benchmark), which needs somewhere to write a file.

# See also

- [Glossary](Glossary) -- any unfamiliar word.
- [FAQ](FAQ) -- shorter answers.
- [Home](Home) -- the interface tour.
