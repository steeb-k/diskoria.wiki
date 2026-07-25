**Diskoria puts an icon in the notification area for every drive it is watching, and shows that drive's temperature on it.** Hover one and a panel appears with the drive's current health. It is designed so you can answer "are my disks all right" without opening the app at all.

<!-- TODO: lead. Say there is an app icon AND one icon per drive, which surprises people the first time. -->

# The icons

<!-- IMAGE: tray/icons.png -->

<!-- TODO: the app icon versus the per-drive icons. Each drive icon draws its current temperature as a number. Colour changes when a drive is in a warning or critical state. Say icons are rebuilt when the drive list changes. -->

# The flyout

<!-- IMAGE: tray/flyout.png -->

<!-- TODO: what hovering a drive icon shows -- model, temperature, health summary. Note it is a real window, not a tooltip, and it dismisses on its own. -->

# The right-click menu

<!-- TODO: what the menu offers -- open, new window, suppress alerts for this drive, quit. Verify against tray.rs before writing; do not guess the item names. -->

# Closing to the tray

<!-- TODO: the rule that catches people. Closing the LAST window only hides it if "Close to system tray" is on; otherwise the process exits and monitoring stops with it. Closing any other window just drops that window. Default is ON for installed builds and OFF for portable, because a portable exe on a USB stick should not linger. Cross-link Settings. -->

<!-- TODO: the one-time notice quoted verbatim -- "Diskoria is minimized to the system tray and keeps monitoring your drives. Right-click the tray icon to quit." -->

# Starting hidden at logon

<!-- TODO: "Launch at startup" plus "Start minimized to the system tray at logon". The scheduled task launches with --minimized so it comes up tray-only. Cross-link Settings. -->

# Multiple windows

<!-- TODO: the accent-filled "New Window" button in the title bar. Why you would want one: run a test on one drive while reading health on another. Note the rule -- one test per physical drive across ALL windows, and a drive under test elsewhere is greyed in the other window's dropdown with a tooltip saying so. -->

# If something goes wrong

<!-- TODO: icons missing (Windows hides notification icons by default -- tell them to check the overflow); temperature showing as a dash (drive reports no temperature, e.g. over USB); flyout not appearing; monitoring off entirely. -->

# See also

<!-- TODO: Monitoring and Alerts, Settings, Home (the interface tour). -->
