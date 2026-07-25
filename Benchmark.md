**Benchmark measures how fast a volume actually reads and writes.** It creates a temporary file, times four different kinds of access against it, and deletes it afterwards.

This is the page for "why is this disk slow". The other pages answer "is this disk broken".

**It writes a temporary file.** That makes it neither destructive nor read-only: nothing you have is at risk, but the volume needs free space and needs to be writable.

# When you would use this

- Comparing a drive against the speed it was sold at.
- Checking whether an SSD has fallen off a performance cliff.
- Proving that a USB enclosure or cable is the bottleneck rather than the drive.
- Before and after a change, to see whether it did anything.

# At a glance

![The Benchmark page before a run](images/benchmark/benchmark-page.png)

The **drive picker**, then a **volume picker** below it, then **Start Test**, then a **progress card** and the **four result tiles**.

**This is the only page that picks a volume, not just a disk.** It works by writing a file, so it needs somewhere to put one -- a drive letter, a file system, free space. A disk with no mounted volume cannot be benchmarked at all, even though the sector pages will happily test it.

# The four numbers

| Tile | What it measures |
|---|---|
| **SEQUENTIAL READ** | One long continuous read |
| **SEQUENTIAL WRITE** | One long continuous write |
| **RANDOM 4K READ** | Thousands of tiny scattered reads |
| **RANDOM 4K WRITE** | Thousands of tiny scattered writes |

**Sequential** is what a big file copy or a disk image does. It is the number on the box.

**Random 4K** is what booting, launching applications, and searching do. It is thousands of small accesses to scattered places.

**The random figures are what you feel day to day.** A drive with excellent sequential numbers and poor random ones will still feel slow, and this is the single most common reason a "fast" drive disappoints. It is also the whole reason an SSD feels quicker than a hard disk: the sequential gap is large, the random gap is enormous.

![All four results after a completed run](images/benchmark/benchmark-complete.png)

# Step by step

1. **Pick the drive.**
2. **Pick the volume.** Most disks have one obvious choice; Diskoria pre-selects the largest non-system one.
3. **Press Start Test.**
4. **Watch the tiles fill.**

![A run in progress -- the tiles fill one at a time](images/benchmark/benchmark-progress.png)

The tiles fill **one at a time, in order**, not all at once. A run part-way through legitimately shows two numbers and two dashes; the operation label above the bar says which test is running.

# What the controls do

| Control | What it does |
|---|---|
| Refresh | Re-scans for drives and volumes. |
| Drive dropdown | Picks the physical disk. |
| Volume dropdown | Picks which volume on that disk to write the test file to. |
| Start Test | Begins. Writes a temporary file, then deletes it. |
| Stop Test | Aborts. The temporary file is cleaned up. |
| Dismiss | Clears an error banner. |

# What affects the result

A benchmark that is quietly wrong is worse than no benchmark, so:

- **Other activity on the machine.** Anything else reading or writing that disk competes with the test.
- **Free space.** A nearly-full volume, especially an SSD, is measurably slower.
- **SSD write caches.** Many SSDs absorb a short burst at high speed and then drop sharply. A short test can flatter a drive that would collapse under sustained load.
- **The enclosure and cable.** A fast NVMe drive in a slow USB bridge reports the bridge's speed. If the numbers look capped at a suspiciously round figure, suspect the connection.
- **Heat.** A hot NVMe drive throttles. Check the temperature on [Drive Health](Drive-Health) straight after a run.
- **A failing drive.** A drive retrying bad reads is slow for a reason no benchmark will name. If the numbers are far below expectation, run a [Sector Read Test](Sector-Read-Test) and look for a trough.

# If something goes wrong

**"No mounted volume on this disk for testing."** -- the disk has no formatted, mounted volume. Nothing is wrong with the drive; there is just nowhere to write the file.

**"This volume is BitLocker-locked. Speed tests cannot run on locked volumes."** -- unlock it first.

**"The volume was no longer available during the speed test. Test has been stopped."** -- the volume disappeared mid-run, usually a USB drive dropping off.

**"This drive is being tested in another window."** -- one test per physical drive across all windows. Hover the greyed entry and the app tells you exactly this.

**The drive selection changed by itself.** Selecting a partition-less drive on this page can move the shared drive selection, because this page needs a volume and the others do not. If the drive you picked elsewhere is not the one shown when you come back, this is why.

# See also

- [Drive Health](Drive-Health) -- is it hot, is it worn?
- [Sector Read Test](Sector-Read-Test) -- is the surface sound?
- [Glossary](Glossary) -- sequential, random, 4K, IOPS, queue depth.
