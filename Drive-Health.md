**Drive Health shows what a drive says about itself.** Every modern disk keeps its own running tally of errors, hours, temperature and wear, and reports it on request. This page reads that tally and lays it out. It is the first page Diskoria opens on, and usually the first question worth asking.

<!-- TODO: lead. Subtitle is "Monitor drive health by viewing self-reported diagnostics." Say what self-reported means and why it matters: the drive is the witness, not an independent judge. -->

# When you would use this

<!-- TODO: before trusting a used drive; when a machine feels slow or has lost files; on a schedule if you keep anything you cannot lose; after a power cut or a bad shutdown. -->

# At a glance

<!-- IMAGE: drive-health/page.png -- numbered callouts -->

<!-- TODO: name the regions: the drive picker, "Export Log", "Vitals" with the LIVE badge, "Attributes", and the "Temperature History" chart with its 1 h / 6 h / 12 h / 24 h / 7 d tabs. -->

# What you see depends on the drive

<!-- TODO: this is the thing that confuses people, so it goes early. Three different drives give three different pages, because three different standards are being read. -->

## SATA drives -- the attribute table

<!-- IMAGE: drive-health/ata.png -->

<!-- TODO: the S.M.A.R.T. attribute cards. Each has Cur / Wst / Thr / Raw and a hex ID. Explain those four in plain language: Current is the normalised score now, Worst is the lowest it has ever been, Threshold is the level the maker calls failure, Raw is the actual count. Say the RAW number is usually what you care about and the normalised ones are vendor-specific. -->

<!-- TODO: the coloured stripe on each card -- good / warning / failed / info. Quote a couple of the app's own descriptions verbatim, e.g. "Sectors remapped to reserve area due to uncorrectable errors." (0x05) and "Sectors waiting to be remapped -- read/write may still succeed." (0xC5). -->

<!-- TODO: which attributes actually matter. Reallocated Sectors (05), Current Pending Sectors (C5), Uncorrectable Sectors (C6), UltraDMA CRC Errors (C7 -- usually a cable, not the drive). Everything else is context. -->

## NVMe drives -- the vitals list

<!-- IMAGE: drive-health/nvme.png -->

<!-- TODO: Temperature, Wear Level, Available Spare (with its threshold), Power-On Hours, Power Cycles, Data Written, Unsafe Shutdowns, Media Errors, Critical Warning. Quote "Cumulative host data written in 512 KiB units (NVMe spec)." and "Remaining spare NAND blocks the controller can use for remapping bad cells." Note Media Errors above zero "warrants attention" -- the app says so itself. -->

## USB drives -- nothing

<!-- IMAGE: drive-health/usb.png -->

<!-- TODO: quote "SMART is not available over USB connections." Explain why: the USB bridge chip does not pass the commands through. This is a limit of the connection, not a verdict on the drive. Say what to do instead -- connect it directly, or use Sector Read Test, which needs no SMART support. -->

# The one that catches people out

<!-- TODO: THE headline lesson for this page, and the failure mode that silently does nothing. Windows' own predict-fail flag can read healthy on a drive whose attributes are already warning. A drive with reallocated sectors climbing will happily report "OK" to Windows. Teach the reader to read the attribute table, not the one-word verdict. -->

# Temperature history

<!-- IMAGE: drive-health/history.png -->

<!-- TODO: filled by background monitoring, not by this page. If it says "No history data yet -- collecting on next monitor cycle" then monitoring has not run yet or is off; link Monitoring and Alerts. Range tabs 1 h / 6 h / 12 h / 24 h / 7 d; "No data in this time window" when the range is emptier than the tab. -->

# What the controls do

<!-- TODO: table. Refresh, drive dropdown, Export Log ("HTML file"), the range tabs, click-to-zoom on the chart ("Click to zoom"). -->

# If something goes wrong

<!-- TODO: "Reading drive health..." that never resolves; "No physical disks found."; "Storage health reporting is only available on Windows."; needs Administrator. -->

# See also

<!-- TODO: Sector Read Test (test the surface rather than ask the drive), Monitoring and Alerts, Glossary. -->
