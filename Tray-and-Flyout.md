**Diskoria puts an icon in the notification area<sup><sup>[?](Glossary#notification-area "The icons by the clock, often called the system tray.")</sup></sup> for every drive it is watching, and draws that drive's temperature on it.** Hover one and a panel appears with the drive's current health.

The point is to answer "are my disks all right" without opening the app at all.

# The icons

There is **an app icon, and one icon per drive**, which surprises people the first time. If you have three drives you get four icons.

**Each drive icon is a little thermometer.** Its fill level tracks that drive's temperature from 0 to 100 degC, and its colour changes as the drive warms up -- so a glance at the notification area is a glance at every drive at once, without reading a single number.

![The tray icons at each temperature band, and the two alert states](images/tray/tray-icons.png)

| Colour | Temperature |
|---|---|
| Green | Under 45 degC |
| Yellow | 45 to 59 degC |
| Orange | 60 to 69 degC |
| Red | 70 degC and above |
| Grey, half full | No reading -- the drive does not report a temperature |

When a drive raises an alert its icon is replaced entirely, by a solid block with an exclamation mark: **yellow for a warning, red for a critical**. That state persists after the notification has gone, which is the point -- a toast<sup><sup>[?](Glossary#toast "The pop-up notification Windows shows for an alert.")</sup></sup> you missed is still visible by the clock.

These icons are 32 pixels square in real life. They are drawn large above so you can tell them apart. Here is what they actually look like on a taskbar -- at true size on the left, and enlarged on the right:

![Diskoria's icons on a real Windows taskbar, at actual size and enlarged four times](images/tray/tray-in-situ.png)

Two drives, both running cool enough to be green, and then the Diskoria icon itself. At that size you are not reading a value -- you are noticing a colour, which is the whole design: green means you have nothing to think about.

The Diskoria icon sits with them and is not a drive. Right-clicking it gets you the app menu; right-clicking a thermometer gets you that drive's.

The set is rebuilt whenever the drive list changes. **Internal drives get an icon; USB drives only if you ask for one** -- external drives come and go, and a notification area that grows an icon every time something is plugged in is not much of a favour. Turn on **"Show USB drives in the tray"** in [Settings](Settings) and they join the set, and the background poll with it.

**Windows hides notification icons by default.** If you cannot see them, click the arrow next to the clock, and drag the ones you want onto the taskbar proper. This is the most common reason people think the feature is not working.

# The flyout

![The flyout panel for a drive running warm](images/tray/tray-flyout.png)

Hovering a drive icon opens a small panel showing that drive's model, its temperature, its wear percentage, and how long ago the reading was taken -- **"Updated 2m ago"** and so on.

A temperature of **"--degC"** means the drive did not report one. On a USB drive that means its bridge will not forward the health commands; on any drive it can also mean the reading has not landed yet. See [Drive Health](Drive-Health).

The flyout is a real window rather than a tooltip, and it closes itself when the pointer leaves.

# The right-click menus

The **app icon** offers:

- **Open Diskoria**
- **New Window**
- **Quit**

A **drive icon that is currently alerting** offers a different menu, headed **"Ignore alert for:"**, with four choices:

- **1 hour**
- **6 hours**
- **24 hours**
- **7 days**

This suppresses alerts for that one drive for that long. It is the right tool when you already know a drive runs hot and you do not want to be told again this afternoon. It does not turn monitoring off, and it does not affect any other drive.

# Closing to the tray

Here is the rule that catches people:

- **Closing the last window** only hides it if **"Close to system tray"** is on. If it is off, the process exits and **background monitoring stops with it**.
- **Closing any other window** just drops that window. Monitoring is unaffected.

The default differs by build: **on** for installed copies, **off** for the portable exe -- a portable app run off a USB stick should not quietly keep running after you close it. See [Settings](Settings) to change it, and [About](About) for how Diskoria decides which kind of build it is.

The first time it hides rather than quits, it tells you:

> Diskoria is minimized to the system tray and keeps monitoring your drives. Right-click the tray icon to quit.

# Starting hidden at logon

Two settings work together:

- **Launch at startup** -- registers a scheduled task<sup><sup>[?](Glossary#scheduled-task "What 'Launch at startup' creates, so Diskoria runs when you log in.")</sup></sup> so Diskoria starts when you log in.
- **Start minimized to the system tray at logon** -- that task launches it tray-only, with no window.

Together they give you monitoring from the moment you log in, with nothing on screen. See [Settings](Settings).

# More than one window

The accent-coloured **New Window** button in the title bar opens a second, independent window.

The reason to want one: **run a test on one drive while reading health on another.** Each window keeps its own page and its own running test.

One rule applies across all of them: **one test per physical drive.** A drive being tested in one window is greyed out in every other window's dropdown, with a tooltip saying exactly that. The drive is not gone; it is busy.

# If something goes wrong

**No icons at all** -- check the notification-area overflow first. Then check that background monitoring is enabled in [Settings](Settings); with it off there are no per-drive icons to show.

**A temperature that shows as a dash** -- the drive did not report one, or the first reading has not landed yet. On USB it means the bridge will not forward health commands.

**No icon for my external drive** -- turn on "Show USB drives in the tray" in [Settings](Settings). They are left out by default.

**Monitoring stopped when I closed the window** -- "Close to system tray" was off. See above.

# See also

- [Monitoring and Alerts](Monitoring-and-Alerts) -- what is actually being watched, and when it speaks up.
- [Settings](Settings) -- the toggles named above.
- [Home](Home) -- the rest of the interface.
