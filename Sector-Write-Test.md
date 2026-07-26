**The Sector Write Test destroys every byte on the drive you point it at.** It writes a pattern to every sector<sup><sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup></sup> and reads each one back to confirm the write held. There is no undo, no partial mode, and no way to recover what was there afterwards.

Everything else in Diskoria is safe to run on a drive you care about. This page is not. It is the only page in the app that destroys data, and it makes you get past two separate barriers before it will run.

If what you actually want to know is "is this drive failing", you want the [Sector Read Test](Sector-Read-Test) instead. It answers almost the same question without touching a single byte.

# When you would use this

There are three honest reasons to run it:

- **You are about to dispose of or hand on a drive** and want the data gone.
- **You have a drive you have already written off** and want to know whether it is worth keeping as a scratch disk.
- **You want to force a drive to deal with its bad sectors<sup><sup><sup>[?](Glossary#bad-sector "A sector that cannot be read reliably.")</sup></sup></sup>.** Writing to every sector makes the drive either remap a doubtful sector or fail it outright, which turns "pending" sectors into a definite answer.

What is not a reason: general curiosity about a drive's health. That is what the read test<sup><sup><sup>[?](Glossary#read-test "Reads every sector and reports what would not read.")</sup></sup></sup> is for.

# Before it lets you start

Open the page and you do not get controls. You get a wall of text and one button.

![The gate page, shown before any controls exist](images/sector_write/sector-write-gate.png)

The app says, verbatim:

> This test will write data to every sector on the selected drive
> and immediately read it back to verify the write.
>
> ALL EXISTING DATA ON THE DRIVE WILL BE PERMANENTLY DESTROYED.
> This operation cannot be undone.
>
> Do not select a drive that contains any data you wish to keep.
> Only proceed if you intend to wipe this device completely.

The button reads **"I Understand, Continue"**.

**This gate comes back every time you launch Diskoria.** Acknowledging it is never remembered, not in settings and not between windows. That is deliberate: the one thing worse than a scary dialog is a scary dialog you have trained yourself to click through.

# At a glance

Past the gate, the page looks much like the [Sector Read Test](Sector-Read-Test) -- the same drive picker, the same map, the same tabs.

![The unlocked page, ready but not started](images/sector_write/sector-write-page.png)

The subtitle is the one place the difference is stated outright: **"Read + write test -- destroys all data on disk"**.

# Step by step

1. **Pick the drive.** Read the whole picker row, not just the name. The size, the media and bus chips, and the **Drive Letters** line below are your last chance to notice you have selected the wrong disk.
2. **Press Start Test.**
3. **Read the confirmation.** It names the disk. See below.
4. **Press Continue** and the write begins immediately.

# The confirmation

![The confirmation, naming the disk in full](images/sector_write/sector-write-confirm.png)

> **Destroy all data on this drive?**
>
> This test will overwrite every sector on:
>
> Disk 2 -- Corvid Pocket 32GB (29 GB, USB Flash)
>
> All data will be permanently lost. This cannot be undone.

**The line naming the disk is the safety feature.** Not the title, not the red button -- the line in the middle that says which physical disk is about to be erased, with its number, model, size and connection.

Read that line before you read the buttons. If it does not describe the drive you meant, press Cancel.

# What the controls do

| Control | What it does |
|---|---|
| Refresh | Re-scans for drives. Greys out while it works. |
| Drive dropdown | Picks the physical disk. Shows size, media and bus. |
| Start Test | Opens the confirmation. Nothing is written until you confirm. |
| Stop Test | Aborts a run in progress, after its own confirmation. |
| Sector Map | The grid of blocks, coloured by result. |
| Performance Chart | The same run as write speed against position. |
| Export (on the chart) | Saves the chart, optionally inside a full health report. |

## Keeping the evidence

The chart tab has an export button, and it asks:

> **Include health report?**
>
> Embed this chart in a full Drive Health report (HTML), or save just the chart image (PNG).

**Take the report.** After a write test<sup><sup><sup>[?](Glossary#write-test "Writes to every sector and reads it back.")</sup></sup></sup> this is the closest thing to a certificate: it records that every sector was written and read back, alongside the drive's own health data and the date. See [the combined report on Drive Health](Drive-Health#the-combined-report-after-a-test).

That matters more here than on the read test, because the drive is now empty. The report is the only remaining record of what the test found.

**When a control is greyed out, hover it and read why.** Diskoria always says. The one you will meet here is a drive being tested in another window:

> This drive is being tested in another window.

Only one test runs per physical drive across every open window, so the drive is not gone -- it is busy.

# What happens next

![A write test in progress, about two thirds through](images/sector_write/sector-write-running.png)

The map fills left to right, top to bottom. Its legend differs from the read test's in two words, and the difference matters:

| Colour | Means |
|---|---|
| Grey | **Not tested** -- not reached yet |
| Green | **Good (heat)** -- written and verified; darker green took longer |
| Amber | **Slow (>=200 ms)** -- succeeded, but took at least 200 ms |
| Red | **Bad / mismatch** -- the sector took the write and read back **wrong** |

A **mismatch** is a worse signal than the read test's "bad / error". A sector that will not read might just be unreadable; a sector that accepts a write and returns different data is actively lying about storing it. Any red here means the drive should not be trusted with anything.

When the run finishes you get a full-window **PASS**, **WARN** or **FAIL**. A FAIL is raised the moment the first bad block appears, mid-run, which is why it says:

> Press any key to continue.
> (Test has not been stopped.)

The test carries on behind the overlay. Dismissing it does not stop anything.

# Stopping early

> **Stop destructive test?**
>
> The test will be aborted. Partially-overwritten sectors will not be verified.

Be clear about what stopping leaves you with: **a drive that is definitely wiped and only partly checked.** Stopping does not undo the writes already done. If you started this test, the data is already gone.

# If something goes wrong

**"The drive was removed during the test. Test has been stopped."** -- the disk disappeared mid-run. For USB drives this usually means the enclosure dropped off the bus, often from heat or an underpowered port. The drive is now in an unknown, partly-overwritten state.

**The page will not start.** Diskoria needs Administrator<sup><sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup></sup>; it asks at launch and cannot write raw sectors without it.

**"Destructive test error: ..."** -- Windows refused a write. The usual cause is another process holding the disk, most often because it still has a mounted<sup><sup><sup>[?](Glossary#mounted "Windows has given a volume a drive letter, so you can reach it.")</sup></sup></sup> volume<sup><sup><sup>[?](Glossary#volume "A partition that has been formatted and can hold files.")</sup></sup></sup> in use.

# See also

- [Sector Read Test](Sector-Read-Test) -- the same surface question, without destroying anything.
- [Drive Health](Drive-Health) -- what the drive says about itself, before and after.
- [Glossary](Glossary) -- bad sector, remapping<sup><sup><sup>[?](Glossary#remapping "The swap that turns a failing sector into a reallocated one, using a spare.")</sup></sup></sup>, reallocated, pending.
