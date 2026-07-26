**About shows the version you are running, whether it was installed or unpacked, and the manual update check.**

The subtitle reads **"Version information and updates"**.

![The About page, showing the version, the build-type chip and the update button](images/settings_about/about-page.png)

# Installed or portable

A chip on this page says which kind of build you are running. The distinction is not cosmetic -- it changes what the app will do.

**How Diskoria decides:** the installer writes a registry marker naming the directory it installed into. A build counts as **Installed** only when that marker names the directory the running executable is actually in.

The honest consequence: **copy an installed `diskoria.exe` somewhere else and it becomes portable again.** That is correct behaviour rather than a bug -- a loose exe in a folder has none of the things an installed copy has.

What actually differs:

| | Installed | Portable |
|---|---|---|
| Update checks | Yes | No |
| "Close to system tray" default | On | Off |
| Launch at startup | Task created by the installer | Not set up |

# Checking for updates

Press the button and the states run:

- **"Checking for updates..."**
- **"Up to date"** -- with **"You are running the latest release."**
- **"Update available"** -- the download starts on its own
- **"Downloading update..."**
- **"Update ready"** -- then **"Update now"** or **"Update on close"**
- **"Update check failed"** -- no network, or GitHub unreachable

An **automatic** check on launch stays silent unless it finds something. A "you are up to date" box on every single launch is noise, so it does not do that; the About button is where you go to be told either way.

Choosing **Update now** closes Diskoria and runs the installer. **Update on close** leaves it staged until you quit.

# The greyed button

On a portable build the check button is disabled. Hover it:

> Unavailable -- updates are handled by the installer

**This is the reflex worth learning across the whole app: when something is greyed out, hover it and read why.** Diskoria always says.

The reason here: the release asset the updater downloads is the **installer**. Applying it to a portable copy would silently turn it into an installed one, somewhere you did not choose. So a portable build declines. To update one, download the new version yourself.

# What it talks to

The only thing Diskoria contacts on its own is the GitHub releases API, to ask what the latest version is. Nothing else is sent or fetched in the background, and turning off automatic checks in [Settings](Settings) stops even that.

The project and donation links on this page open in your browser only when you click them.

# See also

- [Settings](Settings) -- automatic checks, and the close-to-tray default this page explains.
- [Home](Home) -- installing, and the Administrator<sup><sup><sup>[?](Glossary#administrator-elevation-uac "The permission level needed to read raw disks.")</sup></sup></sup> requirement.
- [FAQ](FAQ) -- short answers, including why the update button might be greyed.
