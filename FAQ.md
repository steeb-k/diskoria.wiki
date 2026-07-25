**Short answers to the questions that come up most.** Anything needing more than a paragraph links to the page that covers it.

<!-- TODO: lead. -->

# Is any of this going to erase my data?

<!-- TODO: first question, because it is the one people actually worry about. One page destroys data -- Sector Write Test -- and it gates itself twice. Benchmark writes a temporary file and deletes it. Everything else only reads. -->

# Why does it ask for Administrator every time?

<!-- TODO: raw sector reads and SMART commands both need it; the manifest requests it so Windows prompts up front rather than failing halfway. -->

# Why does my USB drive show no health data?

<!-- TODO: the USB bridge does not pass the commands through. Quote "SMART is not available over USB connections." Say what still works: sector tests and Benchmark. -->

# Drive Health says the drive is fine but it feels broken. Who is right?

<!-- TODO: the flagship answer. Self-reported health is a logbook, not a verdict. Run a Sector Read Test. Point at the Drive Health section on this exact trap. -->

# The sector test passed. Is the drive definitely healthy?

<!-- TODO: no -- it proves the sectors it read were readable today. Cross-check the attribute table. Name it as the failure mode that reports success on a dying drive. -->

# How long does a full scan take?

<!-- TODO: honest answer -- it scales with capacity and speed, so a large spinning disk is hours. It can run while you use the machine, and stopping it harms nothing. -->

# Can I test two drives at once?

<!-- TODO: yes, in two windows -- one test per physical drive across all of them. Explain the greyed dropdown entry and its tooltip. -->

# Why is the temperature chart empty?

<!-- TODO: background monitoring is off or has not polled yet. Quote "No history data yet -- collecting on next monitor cycle". Cross-link Monitoring and Alerts. -->

# I closed the window. Is it still watching my drives?

<!-- TODO: depends on "Close to system tray". Explain both outcomes and where to change it. -->

# Why can I not check for updates?

<!-- TODO: portable builds. Quote "Unavailable -- updates are handled by the installer" and explain that the downloaded asset IS the installer. -->

# Does Diskoria phone home?

<!-- TODO: answer plainly -- the only network access is the update check against the GitHub releases API, and it can be turned off. Verify against update.rs and github_config.rs before writing this; do not guess. -->

# Where does it keep its files?

<!-- TODO: %PROGRAMDATA%\Diskoria -- settings, the temperature history database, logs. -->

# See also

<!-- TODO: Common Tasks, Glossary. -->
