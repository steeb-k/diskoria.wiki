**Background monitoring watches your drives while Diskoria is not in front of you.** It wakes on a timer, reads each drive's health, records the temperature, and raises an alert if something crosses a line you set. It is the difference between finding out a drive is failing and being told.

<!-- TODO: lead. Say it runs as long as the process is alive -- including when the window is closed to the tray -- and that closing the last window with "Close to system tray" off stops it. -->

# What it does on each cycle

<!-- TODO: reads SMART for every drive; stores a temperature point; compares against the thresholds; fires a Windows notification and changes the tray icon if a threshold is crossed. Default poll interval is 3 minutes. -->

# Turning it on

<!-- TODO: Settings -> "Enable background monitoring", "Poll interval". Note it is on by default. Cross-link Settings. -->

<!-- IMAGE: monitoring/settings.png -->

# The alerts

<!-- TODO: quote the conditions verbatim from the Settings labels -- "Temperature warning  ({}deg C)", "Temperature critical  ({}deg C)", "Wear level alert  ({}%)". Defaults: warn 60, critical 70, wear 90. -->

<!-- TODO: the full condition list the engine actually checks, in plain language: temperature warning, temperature critical, NVMe critical warning flag, NEW reallocated sectors, NEW pending sectors, NEW uncorrectable sectors, wear over threshold, available spare low. Stress that the sector ones fire on an INCREASE, not on a non-zero count -- a drive that reallocated 24 sectors two years ago and has been stable since will not nag you. -->

# What an alert looks like

<!-- IMAGE: monitoring/toast.png -->

<!-- TODO: the Windows toast -- title "Diskoria -- Drive {model} (Warning)" or "(Critical)", body is the detail line. Plus the tray icon changing. Cross-link Tray and Flyout. -->

# Cooldowns, so it does not nag

<!-- TODO: each (drive, condition) pair has a cooldown, persisted across restarts in the history database. Explain why: a drive sitting at 61 deg C would otherwise alert every poll. Also mention per-drive suppression from the tray menu. -->

# Temperature history

<!-- TODO: where the data on the Drive Health chart comes from. Up to 7 days, stored in a SQLite file under %PROGRAMDATA%\Diskoria. If monitoring is off, that chart stays empty forever -- which is the most common reason it looks broken. -->

# Testing it without waiting

<!-- TODO: Settings has "Test notifications" with Warning / Critical buttons, so you can confirm toasts actually appear on your machine before relying on them. Worth doing once -- Windows Focus Assist silently eats notifications. -->

# If something goes wrong

<!-- TODO: no toasts (Focus Assist / notification settings / AUMID); chart empty (monitoring off, or has not polled yet); monitoring stops when the process exits; USB drives report no SMART so they cannot be monitored -- cross-link Drive Health. -->

# See also

<!-- TODO: Settings, Tray and Flyout, Drive Health. -->
