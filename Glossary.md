**Every term this wiki uses, in plain language.** Nothing here assumes you already know what a sector is.

Terms marked with a superscript question mark elsewhere in this wiki link back here. Hover one and your browser shows the short definition; click it to land on the full entry.

# Storage basics

### Sector

The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096. When people say "bad sector" they mean one of these has gone unreadable.

### Block

Diskoria's unit for a scan. It divides the whole drive into 1000 blocks so the map fits on screen; one cell on the [Sector Map](Sector-Read-Test) is one block, which is many thousands of sectors.

### Partition

A division of a physical disk. A disk can have partitions with no volumes, which is why it can appear on the sector pages but not in [Benchmark](Benchmark).

### Volume

A partition that has been formatted and can hold files.

### Mounted

Windows has given a volume a drive letter, so you can reach it.

### File system

How files are arranged inside a volume: NTFS, exFAT, FAT32.

### Physical disk vs drive letter

`C:` is a volume; `Disk 0` is the hardware. One disk can hold several letters. The sector tests work on the hardware; [Benchmark](Benchmark) works on a letter.

# Kinds of drive

### HDD

A spinning magnetic disk with moving heads. Slower toward the middle, which is why a healthy scan slopes downward.

### SSD

Solid-state flash with no moving parts. Fast and even across its whole surface, but the flash wears out with writes.

### NVMe

An SSD attached over PCI Express rather than the older SATA cable. Much faster, and it reports health differently.

### eMMC

Flash soldered into tablets and small laptops.

### UFS

Universal Flash Storage. A faster successor to eMMC, found in newer mobile hardware.

### Bus

How the drive is attached: SATA, NVMe or USB. The bus shapes what health data is reachable -- a USB drive's depends on whether its bridge chip forwards the health commands, which most do.

# Health and failure

### S.M.A.R.T.

Self-Monitoring, Analysis and Reporting Technology. In practice, the drive's own logbook: a set of counters it keeps about itself and hands over when asked. It is a witness, not an examination.

### Attribute

One line of that logbook, with an ID like `05`.

### Normalised value

A vendor-invented score, usually starting at 100 or 200 and falling. Because the scales differ between makers, the raw value is usually the one worth reading.

### Threshold

The normalised value the maker calls failure.

### Raw value

The actual count behind an attribute -- the real number of sectors, hours or events. Usually more useful than the normalised score.

### Bad sector

A sector that cannot be read reliably.

### Pending sector

A sector the drive has found doubtful but has not given up on. It either recovers or becomes reallocated.

### Reallocated sector

A sector the drive gave up on and replaced with a spare.

### Remapping

The swap that turns a failing sector into a reallocated one, using a spare.

### Spare area

The reserve pool of sectors a drive keeps for remapping.

The life cycle is worth holding in your head: **a sector goes doubtful (pending), then either recovers or is swapped out of the spare pool (reallocated), and eventually the spare pool runs out.** Reallocated sectors climbing means the drive is spending its reserves.

### Uncorrectable sector

A sector that could not be recovered at all. Whatever was there is gone.

### Wear levelling

Spreading writes evenly across flash so no one area dies early.

### Percentage used

How much of a flash drive's rated write endurance has been spent.

### Endurance (TBW)

Terabytes Written -- how much writing the maker expects the drive to survive.

### Predict-fail

The single yes/no health flag Windows exposes. It can read healthy on a drive whose attributes are already warning, which is the trap [Drive Health](Drive-Health) exists to explain.

# Testing

### Read test

Reads every sector and reports what would not read. Changes nothing.

### Write test

Writes to every sector and reads it back. Destroys everything on the drive.

### Surface scan

Either of the above, going over the whole drive rather than sampling.

### Verify

Reading data back to confirm it matches what was written.

### Heat map

The coloured grid on the sector pages. Colour is read latency, scaled against this drive's own fastest and slowest good blocks, so it is not comparable between drives.

### Slow block

A block that read successfully but took at least 200 ms.

# Speed

### Sequential

One long continuous stream, like copying a large file.

### Random

Many small accesses to scattered places, like booting or launching an application.

### 4K

The size of those small accesses -- 4096 bytes. Random performance is what you feel day to day: a drive with excellent sequential numbers and poor random ones still feels slow.

### Throughput

How much data moves per second -- MB/s, which is what [Benchmark](Benchmark) reports.

### Latency

How long one operation takes.

### IOPS

Input/output operations per second. Another way of saying the same thing as random throughput.

### Queue depth

How many requests are in flight at once. Deeper queues flatter SSDs.

# Windows

### Administrator (elevation, UAC)

The permission level needed to read raw disks. Diskoria asks at every launch and cannot work without it.

### WMI

The Windows service Diskoria asks for the list of disks.

### BitLocker

Windows drive encryption. A locked volume cannot be benchmarked.

### Notification area

The icons by the clock, often called the system tray.

### Toast

The pop-up notification Windows shows for an alert.

### Scheduled task

What "Launch at startup" creates, so Diskoria runs when you log in.

# See also

- [FAQ](FAQ)
- [Common Tasks](Common-Tasks)
