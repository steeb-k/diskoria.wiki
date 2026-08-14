**Short answers to the questions that come up most.** Anything needing more than a paragraph links to the page that covers it.

# Is any of this going to erase my data?

**One page does: the [Sector Write Test](Sector-Write-Test).** It says so in its own subtitle, makes you get past a full-page warning, and then names the exact disk in a confirmation before it writes anything.

[Benchmark](Benchmark) writes a temporary file and deletes it afterwards.

Everything else -- [Drive Health](Drive-Health), [Sector Read Test](Sector-Read-Test), monitoring -- only reads.

# Why does it ask for Administrator every time?

Reading raw sectors<sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup> and issuing health commands both require it. Diskoria asks up front through UAC<sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup> rather than starting and failing halfway through a scan. This is expected, not a warning sign.

# Why does my USB drive show no health data?

Most of them do. An external hard disk or SSD<sup><sup>[?](Glossary#ssd "Solid-state flash with no moving parts.")</sup></sup> reports the same attribute table it would plugged in directly. If yours says this instead:

> This USB enclosure does not forward SMART commands to the drive. Connecting the drive directly, or to an enclosure that supports SAT pass-through, will show its health.

then it is one of the three cases that cannot report: a plain flash drive or card reader, which mostly do not implement S.M.A.R.T.<sup><sup>[?](Glossary#smart "Self-Monitoring, Analysis and Reporting Technology.")</sup></sup> at all; an older or cheaper bridge chip that will not carry the commands; or an enclosure holding an NVMe<sup><sup>[?](Glossary#nvme "An SSD attached over PCI Express rather than the older SATA cable.")</sup></sup> drive, which uses a manufacturer-specific protocol Diskoria does not speak.

**This is a limit of the connection, not a verdict on the drive.** The same disk connected directly will usually report fine, and [Sector Read Test](Sector-Read-Test) and [Benchmark](Benchmark) both work either way, because neither needs S.M.A.R.T.

**If you are on a version before 1.7.2, that is the whole answer** -- Diskoria did not ask USB drives at all. Update and try again.

# Drive Health says the drive is fine but it feels broken. Who is right?

Possibly both. Self-reported health is a logbook, not an examination -- it tells you what the drive has noticed about itself.

Run a [Sector Read Test](Sector-Read-Test) for an independent check, and see [the rubric in Common Tasks](Common-Tasks#is-my-drive-dying) for how to read the two together.

# The sector test passed. Is the drive definitely healthy?

**No.** It proves every sector was readable *today*.

A drive can read perfectly end to end while its reallocated-sector count climbs every week. That drive is failing. Cross-check the attribute table on [Drive Health](Drive-Health) -- this is the failure mode that quietly reports success.

# How long does a full scan take?

It scales with capacity and speed, so a large spinning disk is hours and a fast NVMe is much less. You can keep using the machine while it runs, and stopping it harms nothing.

# Can I test two drives at once?

Yes -- open a second window with the **New Window** button. **One test per physical drive** across all windows; a drive already under test is greyed out elsewhere with a tooltip saying so.

# Why is the temperature chart empty?

> No history data yet -- collecting on next monitor cycle

Background monitoring is off, or has not completed a poll yet. The chart is filled by monitoring, not by opening the page. See [Monitoring and Alerts](Monitoring-and-Alerts).

# I closed the window. Is it still watching my drives?

Depends on **"Close to system tray"** in [Settings](Settings). On, and it keeps monitoring from the tray. Off, and the process exits and monitoring stops.

The default is on for installed builds, off for portable ones.

# Why can I not check for updates?

You are running a portable build:

> Unavailable -- updates are handled by the installer

The asset the updater downloads **is the installer**, so applying it would silently convert your portable copy into an installed one. See [About](About).

**If you *did* install Diskoria and still see this,** a portable copy was probably already running when you launched the installed one. Diskoria allows a single instance per machine, and the guard does not distinguish the two builds -- so launching the installed copy just brings the portable window to the front, and that window is still portable. Close the portable copy, **including its tray icon**, then start Diskoria again. The About page's Installed / Portable chip tells you which one you are looking at.

# Does Diskoria phone home?

The only thing it contacts on its own is the **GitHub releases API**, to ask what the latest version is. That is the whole of its automatic network activity, and turning off automatic update checks in [Settings](Settings) stops it.

The project and donation links on the [About](About) page open in your browser only when you click them.

# Can I save a drive's health report?

Yes -- **Export Log** on [Drive Health](Drive-Health#export-log) writes the whole page to one self-contained HTML file, named after the drive and stamped with the date. Open it in any browser, or attach it to an RMA claim.

# Where does it keep its files?

Under `%PROGRAMDATA%\Diskoria` -- settings, the temperature history database, and logs.

# Why are there so many tray icons?

One for the app, plus **one per drive**. Each drive's is a small thermometer whose fill and colour track that drive's temperature. If you cannot see them, check the notification-area overflow -- Windows hides new icons by default. See [Tray and Flyout](Tray-and-Flyout).

# See also

- [Common Tasks](Common-Tasks) -- longer answers, organised by goal.
- [Glossary](Glossary) -- any unfamiliar word.
