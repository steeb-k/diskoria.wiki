**Diskoria is a storage health and testing tool for Windows.** It reads what your drives report about themselves, scans them sector<sup><sup>[?](Glossary#sector "The smallest chunk a drive can read or write, traditionally 512 bytes, now usually 4096.")</sup></sup> by sector for unreadable or slow areas, measures how fast they really are, and can watch them in the background and tell you when something changes.

It is for anyone who needs to know whether a disk can be trusted -- before buying one second-hand, before relying on one, or when a machine has started behaving oddly. There is no account, nothing to configure, and no paid tier.

**This wiki assumes you have never used a disk diagnostic tool before.** If a word is unfamiliar, it is in the [Glossary](Glossary).

# New here? Start with these

- **[Common Tasks](Common-Tasks)** -- start here if you have a goal, like "is this drive dying?". Most people want this page.
- **[Glossary](Glossary)** -- every term this wiki uses, in plain language.
- **[FAQ](FAQ)** -- short answers to the questions that come up most.

If you would rather understand the app before using it, read **The Diskoria window** below, then [Drive Health](Drive-Health).

# Before you start

## What you need

- **Windows 10 or 11**, x64 or ARM64.
- **Administrator<sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup> rights** on the machine.

That is the whole list.

## Installing

There are two forms: an **installer** and a **portable executable**. Either works, and they differ in three ways worth knowing:

| | Installed | Portable |
|---|---|---|
| Update checks | Yes | No -- download the new version yourself |
| Keeps monitoring when you close the window | Yes, by default | No, by default |
| Can start with Windows | Set up by the installer | Not set up |

[About](About) explains how Diskoria decides which one it is -- and why copying an installed executable elsewhere turns it back into a portable one.

## The Administrator prompt

**Diskoria asks for Administrator every time it starts, and cannot work without it.** Reading raw sectors and issuing health commands to a drive both require it.

This is expected, not a warning sign. It asks up front rather than failing part-way through a two-hour scan.

# The Diskoria window

![The Diskoria window with its regions numbered](images/shell_tour/shell-window-annotated.png)

1. **New Window** -- opens a second, independent window. Accent-coloured because it is the title bar's only real action.
2. **Minimise, maximise, close** -- on their own darker strip, so they read as one group with the button beside them.
3. **The brand block** -- the app mark, with the Diskoria wordmark under it, at the top of the sidebar.
4. **The selected page** -- marked by an accent bar down its left edge and a tinted row.
5. **About and Settings** -- pinned to the bottom, always in the same place.
6. **Page title and subtitle** -- the subtitle is worth reading. On the Sector Write Test it is the first place the app tells you the page destroys data.
7. **The drive picker** -- two rows: the drive's name, then chips for its size, media type and connection.
8. **The content column** -- stops widening at 800 pixels and stays centred, so text never stretches into an unreadable line on a wide monitor.

## The sidebar

Six pages, in a deliberate order:

- **[Drive Health](Drive-Health)** -- what the drive says about itself. The page the app opens on.
- **[Sector Read Test](Sector-Read-Test)** -- read every sector, change nothing.
- **[Sector Write Test](Sector-Write-Test)** -- write to every sector. **Destroys all data.**
- **[Benchmark](Benchmark)** -- how fast, rather than how sound.

and pinned at the bottom, **[About](About)** and **[Settings](Settings)**.

## Keyboard

Hold **Alt** and each page name underlines a letter:

![Alt held, showing the underlined mnemonic on each page name](images/shell_tour/shell-alt-mnemonics.png)

**H** Drive Health, **R** Sector Read Test, **W** Sector Write Test, **B** Benchmark, **A** About, **S** Settings. Tab moves through the controls on a page in a deliberate order.

## More than one window

The **New Window** button opens another window with its own page and its own running test -- so you can scan one drive while reading health on another.

One rule holds across all of them: **one test per physical drive.** A drive under test in one window is greyed out in every other window's dropdown.

## The reflex worth learning

**When a control is greyed out, hover it and read the tooltip. Diskoria always says why.**

The two you will meet first:

> This drive is being tested in another window.

> Unavailable -- updates are handled by the installer

Neither is a fault. Both are the app explaining itself, and this habit will save you more time than anything else on this page.

# Which page do I want?

| You want to know | Go to |
|---|---|
| Is this drive dying? | [Drive Health](Drive-Health), then [Sector Read Test](Sector-Read-Test) |
| Are there bad sectors? | [Sector Read Test](Sector-Read-Test) |
| Why is it slow? | [Benchmark](Benchmark) |
| I want to wipe a drive and verify it | [Sector Write Test](Sector-Write-Test) |
| Tell me if something changes | [Monitoring and Alerts](Monitoring-and-Alerts) |

# Safety

**Exactly one page in Diskoria destroys data: the [Sector Write Test](Sector-Write-Test).** It makes you get past a full-page warning every single run, and then a confirmation naming the exact disk, before it writes anything.

[Benchmark](Benchmark) writes a temporary file and removes it. Everything else only reads.

# See also

**The app, page by page**

- [Drive Health](Drive-Health)
- [Sector Read Test](Sector-Read-Test)
- [Sector Write Test](Sector-Write-Test)
- [Benchmark](Benchmark)
- [Settings](Settings)
- [About](About)

**Running in the background**

- [Monitoring and Alerts](Monitoring-and-Alerts)
- [Tray and Flyout](Tray-and-Flyout)

**Start here**

- [Common Tasks](Common-Tasks)
- [Glossary](Glossary)
- [FAQ](FAQ)
