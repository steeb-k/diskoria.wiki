**Benchmark measures how fast a volume actually reads and writes.** It creates a temporary file on a mounted volume, times four different kinds of access against it, and deletes it afterwards. It is the page for "why is this disk slow", where the other pages answer "is this disk broken".

<!-- TODO: lead. Subtitle is "Measure sequential and random read/write performance". Say plainly that it writes a temporary file -- it is not destructive, but it is not read-only either, and it needs free space. -->

# When you would use this

<!-- TODO: comparing a drive against its rated speed; checking whether an SSD has fallen off a cliff; proving a USB enclosure or cable is the bottleneck; before and after a change. -->

# At a glance

<!-- IMAGE: benchmark/page.png -->

<!-- TODO: name the regions: drive picker, VOLUME picker (this page picks a volume, not a disk -- the only page that does), Start Test, PROGRESS, and the four result tiles. -->

# The four numbers

<!-- TODO: quote the tile headings verbatim -- "SEQUENTIAL READ", "SEQUENTIAL WRITE", "RANDOM 4K READ", "RANDOM 4K WRITE". -->

<!-- TODO: explain what each is for in plain language. Sequential is one long continuous stream -- copying a big file, restoring an image. Random 4K is thousands of tiny scattered accesses -- booting, launching apps, anything that feels like "responsiveness". Say the sentence that matters: on an SSD the random figures are what you feel day to day, and a drive with great sequential numbers and poor random ones will still feel slow. -->

<!-- IMAGE: benchmark/complete.png -->

# Step by step

<!-- TODO: 1. pick the drive. 2. pick the volume. 3. Start Test. 4. read the tiles as they fill -- they fill one at a time, in order, not all at once. -->

<!-- IMAGE: benchmark/progress.png -- mid-run, showing two tiles filled and the operation label -->

# What the controls do

<!-- TODO: table. Refresh, drive dropdown, volume dropdown, Start Test / Stop Test, Dismiss (on the error banner). -->

# What affects the result

<!-- TODO: the honest caveats, because a benchmark that is quietly wrong is worse than none. Other activity on the machine; free space on the volume; SSD write caches making short runs look fast; USB enclosure and cable; a nearly-full drive; thermal throttling on a hot NVMe (cross-link Drive Health for the temperature). -->

# If something goes wrong

<!-- TODO: quote verbatim -- "No mounted volume on this disk for testing." (an unpartitioned or unformatted disk has nothing to write to), "This volume is BitLocker-locked. Speed tests cannot run on locked volumes.", "The volume was no longer available during the speed test. Test has been stopped.", "This drive is being tested in another window." -->

<!-- TODO: known oddity worth naming -- selecting a partition-less drive here can silently move the shared drive selection. If the drive you picked on another page is not the one shown when you come back, this is why. -->

# See also

<!-- TODO: Drive Health (is it hot? is it worn?), Sector Read Test (is the surface sound?), Glossary (sequential, random, IOPS, queue depth). -->
