**The Sector Write Test destroys every byte on the drive you point it at.** It writes a pattern to every sector and reads each one back to confirm the write held. There is no undo, no partial mode, and no way to recover what was there. Everything else in Diskoria is safe to run on a drive you care about; this page is not.

<!-- TODO: lead. Say destructive in the first sentence, not in a note at the bottom. Name what survives: nothing. Mention that the app makes you pass a gate page before it will even show you the controls. -->

# When you would use this

<!-- TODO: the honest short list. Checking a suspect drive you have already written off; proving a used drive before you trust it; forcing a drive to remap its bad sectors by writing to every one of them. NOT for a drive with data on it. -->

<!-- TODO: say plainly that Sector Read Test answers most of the same questions non-destructively, and link it. If the reader only wants to know "is this drive failing", they want that page, not this one. -->

# Before it lets you start

<!-- TODO: the gate page. Quote it verbatim -- "This test will write data to every sector on the selected drive", "and immediately read it back to verify the write.", "ALL EXISTING DATA ON THE DRIVE WILL BE PERMANENTLY DESTROYED.", "This operation cannot be undone.", "Do not select a drive that contains any data you wish to keep.", "Only proceed if you intend to wipe this device completely." Note the gate is per-run: it comes back every time you launch Diskoria and is never remembered. -->

<!-- IMAGE: sector-write/gate.png -- the blocker page, before any controls exist -->

# At a glance

<!-- TODO: the unlocked page. Subtitle reads "Read + write test -- destroys all data on disk". Same shape as Sector Read Test: drive picker, drive info card, Start Test, then the Sector Map / Performance Chart tabs and a progress card. -->

<!-- IMAGE: sector-write/page.png -->

# Step by step

<!-- TODO: 1. pick the drive -- and check the drive picker chips (size, media, bus) and the Drive Letters line, because that is the last chance to notice you picked the wrong disk. 2. Start Test. 3. the confirmation modal. 4. it runs. -->

# The confirmation

<!-- TODO: quote the modal verbatim: title "Destroy all data on this drive?", body "This test will overwrite every sector on:", then the disk named in full ("Disk 0 -- Aurora NX-1000 1TB (932 GB, NVMe SSD)"), then "All data will be permanently lost. This cannot be undone." Buttons "Cancel" and "Continue". Make the point that naming the disk IS the safety feature -- read that line, not the buttons. -->

<!-- IMAGE: sector-write/confirm.png -->

# What the controls do

<!-- TODO: table. Refresh, drive dropdown, Start Test / Stop Test, the Sector Map and Performance Chart tabs, the export button on the chart. -->

<!-- TODO: the greyed-drive rule. A drive under test in another window is disabled in this dropdown with the tooltip "This drive is being tested in another window." That is the troubleshooting reflex this app rewards: hover the greyed thing and read why. -->

# What happens next

<!-- TODO: reading the map: "Not tested" / "Good (heat)" / "Slow (>=200 ms)" / "Bad / mismatch". Note the write test's bad state is a MISMATCH -- the sector took the write but read back wrong -- which is a different and worse signal than a read error. -->

<!-- TODO: the result overlay: PASS / WARN / FAIL, "Press any key to continue.", and for FAIL "(Test has not been stopped.)" -- a FAIL is raised mid-scan and the test keeps going. -->

# Stopping early

<!-- TODO: quote "Stop destructive test?" and "The test will be aborted. Partially-overwritten sectors will not be verified." Explain what that leaves you with: a drive that is definitely wiped and only partly checked. -->

# If something goes wrong

<!-- TODO: "The drive was removed during the test. Test has been stopped." -- what to do. Also: needs Administrator; a drive with mounted volumes; "Destructive test error: {err}". -->

# See also

<!-- TODO: link Sector Read Test (the non-destructive answer), Drive Health (what SMART says about the same drive), Glossary (bad sector, remap, reallocated). -->
