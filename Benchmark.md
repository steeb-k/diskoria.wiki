**Benchmark measures how fast a volume<sup><sup>[?](Glossary#volume "A partition that has been formatted and can hold files.")</sup></sup> actually reads and writes.** It creates a temporary file, times four different kinds of access against it, and deletes it afterwards.

This is the page for "why is this disk slow". The other pages answer "is this disk broken".

**It writes a temporary file.** That makes it neither destructive nor read-only: nothing you have is at risk, but the volume needs free space and needs to be writable.

# When you would use this

- Comparing a drive against the speed it was sold at.
- Checking whether an SSD<sup><sup>[?](Glossary#ssd "Solid-state flash with no moving parts.")</sup></sup> has fallen off a performance cliff.
- Proving that a USB enclosure or cable is the bottleneck rather than the drive.
- Before and after a change, to see whether it did anything.

# At a glance

![The Benchmark page before a run](images/benchmark/benchmark-page.png)

A **volume picker**, then **Start Test**, then a **progress card** and the **four result tiles**.

**This is the only page whose picker lists volumes rather than disks.** Each entry names a mount point and the model of the disk behind it, and its first chip is the volume's free space where the other pages show the disk's total size. That is because the test works by writing a file, so it needs somewhere to put one -- a drive letter, a file system<sup><sup>[?](Glossary#file-system "How files are arranged inside a volume: NTFS, exFAT, FAT32.")</sup></sup>, free space. A disk with no mounted<sup><sup>[?](Glossary#mounted "Windows has given a volume a drive letter, so you can reach it.")</sup></sup> volume cannot be benchmarked at all, even though the sector<sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup> pages will happily test it.

# The four numbers

| Tile | What it measures |
|---|---|
| **SEQUENTIAL READ** | One long continuous read |
| **SEQUENTIAL WRITE** | One long continuous write |
| **RANDOM 4K READ** | Thousands of tiny scattered reads |
| **RANDOM 4K WRITE** | Thousands of tiny scattered writes |

**Sequential** is what a big file copy or a disk image does. It is the number on the box.

**Random 4K<sup><sup>[?](Glossary#4k "The size of those small accesses -- 4096 bytes.")</sup></sup>** is what booting, launching applications, and searching do. It is thousands of small accesses to scattered places.

**The random figures are what you feel day to day.** A drive with excellent sequential numbers and poor random ones will still feel slow, and this is the single most common reason a "fast" drive disappoints. It is also the whole reason an SSD feels quicker than a hard disk: the sequential gap is large, the random gap is enormous.

![All four results after a completed run](images/benchmark/benchmark-complete.png)

# Step by step

1. **Pick the volume.** The dropdown lists every volume Diskoria can write a test file to, in disk order. It opens on a volume of whichever drive the other pages have selected.
2. **Press Start Test.**
3. **Watch the tiles fill.**

![A run in progress -- the tiles fill one at a time](images/benchmark/benchmark-progress.png)

The tiles fill **one at a time, in order**, not all at once. A run part-way through legitimately shows two numbers and two dashes; under the bar, the progress card names the operation running and its current throughput<sup><sup>[?](Glossary#throughput "How much data moves per second -- MB/s, which is what Benchmark reports.")</sup></sup>.

# What the controls do

| Control | What it does |
|---|---|
| Refresh | Re-scans for drives and volumes. |
| Volume dropdown | Picks which volume to write the test file to. One entry per volume, across every disk. |
| Start Test | Begins. Writes a temporary file, then deletes it. |
| Stop Test | Aborts. The temporary file is cleaned up. |
| Dismiss | Clears an error banner. |

# What affects the result

A benchmark that is quietly wrong is worse than no benchmark, so:

- **Other activity on the machine.** Anything else reading or writing that disk competes with the test.
- **Free space.** A nearly-full volume, especially an SSD, is measurably slower.
- **SSD write caches.** Many SSDs absorb a short burst at high speed and then drop sharply. A short test can flatter a drive that would collapse under sustained load.
- **The enclosure and cable.** A fast NVMe<sup><sup>[?](Glossary#nvme "An SSD attached over PCI Express rather than the older SATA cable.")</sup></sup> drive in a slow USB bridge reports the bridge's speed. If the numbers look capped at a suspiciously round figure, suspect the connection.
- **Heat.** A hot NVMe drive throttles. Check the temperature on [Drive Health](Drive-Health) straight after a run.
- **A failing drive.** A drive retrying bad reads is slow for a reason no benchmark will name. If the numbers are far below expectation, run a [Sector Read Test](Sector-Read-Test) and look for a trough.

# If something goes wrong

**"No mounted volume on this disk. Choose a volume above to benchmark."** -- the drive the other pages have selected has no formatted, mounted volume. Nothing is wrong with it; there is just nowhere to write the file. The disk still appears in the dropdown, greyed, with a **No mounted volume** chip -- listed so you can see what the page was handed, not so you can pick it.

**"This volume is BitLocker-locked. Speed tests cannot run on locked volumes."** -- unlock it first.

**"The volume was no longer available during the speed test. Test has been stopped."** -- the volume disappeared mid-run, usually a USB drive dropping off.

**"This drive is being tested in another window."** -- one test per physical drive across all windows. Hover the greyed entry and the app tells you exactly this.

**The drive selection changed by itself.** Picking a volume here is the one place the Benchmark page moves the drive selection the other pages share -- you chose that disk deliberately, so it follows you to them. Merely visiting this page never moves it: a drive with no volume is listed unselectable instead.

# See also

- [Drive Health](Drive-Health) -- is it hot, is it worn?
- [Sector Read Test](Sector-Read-Test) -- is the surface sound?
- [Glossary](Glossary) -- sequential, random, 4K, IOPS<sup><sup>[?](Glossary#iops "Input/output operations per second.")</sup></sup>, queue depth<sup><sup>[?](Glossary#queue-depth "How many requests are in flight at once.")</sup></sup>.
