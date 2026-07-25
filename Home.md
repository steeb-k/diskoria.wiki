**Diskoria is a storage health and testing tool for Windows.** It reads what your drives report about themselves, scans them sector by sector for unreadable or slow areas, benchmarks how fast they really are, and can watch them in the background and tell you when something changes.

<!-- TODO: lead. Say who it is for: anyone who wants to know whether a disk can be trusted -- before buying used, before relying on it, or when a machine has started behaving oddly. -->

**This wiki assumes you have never used a disk diagnostic tool before.** If a word is unfamiliar, it is in the [Glossary](Glossary).

# New here? Start with these

- **[Common Tasks](Common-Tasks)** -- start here if you have a goal, like "is this drive dying?". Most people want this page.
- **[Glossary](Glossary)** -- every term this wiki uses, in plain language.
- **[FAQ](FAQ)** -- short answers to the questions that come up most.

<!-- TODO: one line pointing readers who want to understand the app first at "The Diskoria window" below, then Drive Health. -->

# Before you start

## What you need

<!-- TODO: Windows 10 or 11, x64 or ARM64. Administrator rights. That is it -- no account, nothing to configure. -->

## Installing

<!-- TODO: installer versus portable exe, and what actually differs -- update checks are installed-only, and the close-to-tray and launch-at-startup defaults differ. Link About for how the app decides which one it is. -->

## The Administrator prompt

<!-- TODO: Diskoria asks for Administrator every time it starts and cannot work without it. Reading raw sectors and issuing SMART commands both require it. This is expected, not a warning sign. -->

# The Diskoria window

<!-- IMAGE: shell/window-annotated.png -- numbered badges and a legend -->

<!-- TODO: the tour. The frameless window with its custom title bar; the accent-filled "New Window" button and the three window buttons on their darker strip; the 240px sidebar with six pages; the content column that stops widening at 800px and stays centred; the status and progress areas. -->

## The sidebar

<!-- TODO: the six pages in order -- Drive Health, Sector Read Test, Sector Write Test, Benchmark, then About and Settings pinned at the bottom. Note the selected row takes an accent bar down its left edge. -->

## Keyboard

<!-- TODO: hold Alt and each page name underlines a letter -- H, R, W, B, A, S. Tab moves through the controls on a page in a deliberate order. -->

## More than one window

<!-- TODO: what the New Window button is for, and the one-test-per-drive rule across windows. Cross-link Tray and Flyout. -->

## The reflex worth learning

<!-- TODO: THE recurring lesson for this app -- when a control is greyed out, hover it and read the tooltip. Diskoria always says why. "This drive is being tested in another window." and "Unavailable -- updates are handled by the installer" are the two you will meet first. -->

# Which page do I want?

<!-- TODO: a short routing table. "Is this drive dying?" -> Drive Health. "Are there bad sectors?" -> Sector Read Test. "Why is it slow?" -> Benchmark. "I want to wipe and verify a drive" -> Sector Write Test. "Tell me if something changes" -> Monitoring and Alerts. -->

# Safety

<!-- TODO: state it once, prominently: exactly one page in Diskoria destroys data, the Sector Write Test, and it makes you pass a gate and a named confirmation before it will run. Everything else is safe on a drive with data on it -- though Benchmark does write a temporary file. -->

# See also

<!-- TODO: links out to every page, grouped as the sidebar groups them. -->
