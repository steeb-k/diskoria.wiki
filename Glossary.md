**Every term this wiki uses, in plain language.** Nothing here assumes you already know what a sector is.

# Storage basics

**Sector** -- the smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096. When people say "bad sector" they mean one of these has gone unreadable.

**Block** -- Diskoria's unit for a scan. It divides the whole drive into 1000 blocks so the map fits on screen; one cell on the [Sector Map](Sector-Read-Test) is one block, which is many thousands of sectors.

**Partition** -- a division of a physical disk. **Volume** -- a partition that has been formatted and can hold files. **Mounted** means Windows has given it a drive letter. A disk can have partitions with no volumes, which is why it can appear on the sector pages but not in [Benchmark](Benchmark).

**File system** -- how files are arranged inside a volume: NTFS, exFAT, FAT32.

**Physical disk vs drive letter** -- `C:` is a volume; `Disk 0` is the hardware. One disk can hold several letters. The sector tests work on the hardware; Benchmark works on a letter.

# Kinds of drive

**HDD** -- a spinning magnetic disk with moving heads. Slower toward the middle, which is why a healthy scan slopes downward.

**SSD** -- solid-state flash with no moving parts. Fast and even across its whole surface, but the flash wears out with writes.

**NVMe** -- an SSD attached over PCI Express rather than the older SATA cable. Much faster, and it reports health differently (see below).

**eMMC / UFS** -- flash soldered into tablets and small laptops.

**Bus** -- how the drive is attached: SATA, NVMe or USB. **The bus decides what health data is reachable**, which is why a USB drive shows no S.M.A.R.T. at all.

# Health and failure

**S.M.A.R.T.** -- Self-Monitoring, Analysis and Reporting Technology. In practice, the drive's own logbook: a set of counters it keeps about itself and hands over when asked. It is a witness, not an examination.

**Attribute** -- one line of that logbook, with an ID like `05`.

**Normalised value** -- a vendor-invented score, usually starting at 100 or 200 and falling. **Threshold** is the value the maker calls failure. **Raw value** is the actual count. Because normalised scales differ between makers, **the raw value is usually the one worth reading**.

**Bad sector** -- a sector that cannot be read reliably.

**Pending sector** -- one the drive has found doubtful but has not given up on. It either recovers or becomes reallocated.

**Reallocated sector** -- one the drive gave up on and replaced with a spare. **Remapping** is that swap. **Spare area** is the pool it comes from.

The life cycle is worth holding in your head: **a sector goes doubtful (pending), then either recovers or is swapped out of the spare pool (reallocated), and eventually the spare pool runs out.** Reallocated sectors climbing means the drive is spending its reserves.

**Uncorrectable sector** -- one that could not be recovered at all. Whatever was there is gone.

**Wear levelling** -- spreading writes evenly across flash so no one area dies early. **Percentage used** is how much of the rated write endurance has been spent. **Endurance (TBW)** is how many terabytes the maker expects the drive to survive.

**Predict-fail** -- the single yes/no health flag Windows exposes. **It can read healthy on a drive whose attributes are already warning**, which is the trap [Drive Health](Drive-Health) exists to explain.

# Testing

**Read test** -- reads every sector and reports what would not read. Changes nothing. **Write test** -- writes to every sector and reads it back. Destroys everything.

**Surface scan** -- either of the above, going over the whole drive rather than sampling.

**Verify** -- reading data back to confirm it matches what was written.

**Heat map** -- the coloured grid on the sector pages. Colour is read latency, scaled against this drive's own fastest and slowest good blocks, so it is **not comparable between drives**.

**Slow block** -- one that read successfully but took at least 200 ms.

# Speed

**Sequential** -- one long continuous stream, like copying a large file.

**Random** -- many small accesses to scattered places, like booting or launching an application. **4K** is the size of those small accesses.

**Random performance is what you feel day to day.** A drive with excellent sequential numbers and poor random ones still feels slow.

**Throughput** is how much moves per second (MB/s -- what [Benchmark](Benchmark) reports). **Latency** is how long one operation takes. **IOPS** is operations per second, another way of saying the same thing as random throughput. **Queue depth** is how many requests are in flight at once; deeper queues flatter SSDs.

# Windows

**Administrator / elevation / UAC** -- the permission level needed to read raw disks. Diskoria asks at every launch and cannot work without it.

**WMI** -- the Windows service Diskoria asks for the list of disks.

**BitLocker** -- Windows drive encryption. A locked volume cannot be benchmarked.

**Notification area** -- the icons by the clock, often called the system tray. **Toast** -- the pop-up notification. **Scheduled task** -- what "Launch at startup" creates.

# See also

- [FAQ](FAQ)
- [Common Tasks](Common-Tasks)
