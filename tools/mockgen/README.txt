mockgen -- screenshot generator for the Diskoria wiki
=====================================================

Deliberately a .txt file, not .md: GitHub renders every .md in a wiki repo as a
wiki page, and this is not one.


WHAT IT IS
----------
A Pillow renderer that redraws the app's windows from the design tokens in
diskoria/src. It is not a screenshot tool and it does not run the app.

Published screenshots are FABRICATED, from the app's real fonts, icons, logo and
design tokens. Real captures are reference material for correcting the mockups,
not wiki assets. Fake data throughout: one invented machine reused across every
image so the wiki reads as a single session, and no real serial, volume label or
path of the author's appears.

DARK THEME ONLY. The generator still supports light -- the palettes are in
theme.py and core/ handles both -- but the wiki ships dark images only.


LAYOUT
------
core/ is a PORTABLE package shared with the phoenix-simulacra wiki, copied
verbatim between checkouts. It never imports theme.py and never hardcodes a
colour that came from an app; apps register fonts/icons/images through
core/assets.py and pass a palette in. Anything MEASURED off a real capture
belongs in this app's theme.py with a MEASURED comment, never in core/.

  core/VERSION        currently 2; bumped by hand on any core change
  core/sync_core.py   diff/copy core between wiki checkouts:
                        python core/sync_core.py --diff ~/phoenix-simulacra.wiki/tools/mockgen
  core/test_core.py   self-tests, including the heat ramp

  theme.py            THIS app's tokens, cross-referenced to diskoria/src
  widgets.py          THIS app's chrome
  scenes/<page>.py    one function per screenshot
  render.py           shim: builds a RenderConfig and calls core

  ../check.py         wiki-wide check; reports a per-page TODO count
  ../capture.ps1      reference captures (launch, resize, PrintWindow, close)
  ../probe.py         pixel run-scans over those captures
  ../glossify.py      links glossary terms from the other pages (see below)

After changing core/, re-render BOTH wikis and byte-compare. Any pixel that
moved is a bug in the change, not an improvement.


ASSETS
------
  ~/diskoria/diskoria/fonts/Inter-Regular.ttf
  ~/diskoria/diskoria/fonts/Inter-Bold.ttf          (no ExtraBold -- Simulacra had one)
  ~/diskoria/diskoria/target/*/build/diskoria-*/out/bootstrap-icons.ttf
      A build step converts the shipped woff2 to ttf. Pillow needs the TTF.
      Resolve by glob with a clear error if the app has not been built yet.
  ~/.cargo/registry/src/*/epaint_default_fonts-*/fonts/Hack-Regular.ttf
      egui's own monospace, and the Benchmark tiles' value font. chrome.rs
      only splices Inter into the Proportional family, so FontFamily::Monospace
      is still epaint's Hack -- which ships in the crate, not the app, hence
      the registry glob. DISKORIA_MONO_TTF overrides.
  ~/diskoria/assets/appicon2.png, appicon2.ico, trayicon.ico, applogo.png

THREE MARKS, DELIBERATELY DIFFERENT -- do not collapse them:
  appicon2.png   the 512px sidebar mark (drawn at 220 in the 240px panel)
  appicon2.ico   the window/notification/About icon, a simpler drawing
  trayicon.ico   simplified again for 16-24px in the tray
  applogo.png    the wordmark. NOT drawn since 1.7.0 -- app.rs
                 FULL_SIDEBAR_USES_APP_ICON is true -- but still registered,
                 because the app keeps its paint path compiled for the same
                 reason.

Set DISKORIA_REPO to override the app checkout location. The About page's
version string is read from diskoria/Cargo.toml, so a release bump only needs
a re-render.


CAPTURING REFERENCE SHOTS
-------------------------
  powershell -File ..\capture.ps1 -Theme dark

Launch, settle, PrintWindow, close. No synthetic clicks and no keystrokes -- the
app is driven entirely by the --page / --demo-* flags added for this purpose
(diskoria/src/demo.rs). That is not a stylistic choice: the Sector Write Test
destroys data, and --demo-confirm exists so its confirmation dialog can be
photographed without going near a real disk.

What matters, learned the hard way:

  - PrintWindow with PW_RENDERFULLCONTENT, not a screen grab. A screen grab puts
    the taskbar over the bottom of the window and depends on z-order.
  - Guard against the transient tiny window winit shows before it sizes the real
    one: require width >= 600 and height >= 400 before capturing.
  - A dev build made with DISKORIA_SKIP_RESOURCE=1 carries no admin manifest, so
    the script needs no elevation. Against a manifested release exe, run the
    script elevated or PrintWindow against the elevated window fails.
  - EVERY scene must carry at least one --demo-* flag. Without one the app is not
    in demo mode, so it joins the single-instance guard and hands off to the
    previous scene's instance instead of drawing. The script has a guard.
  - The script does not build. Captures against a stale exe silently show old
    data; the script refuses to run if any .rs is newer than the exe.
  - Resize to 1280x860 first. The default window is too narrow to exercise
    MAX_CONTENT_W, so the content column never shows its cap.
  - Do not exceed the screen height. A window taller than the display returns
    black below the fold, because nothing offscreen is painted.


GLOSSARY LINKING
----------------
  python tools/glossify.py           annotate
  python tools/glossify.py --strip   remove every marker
  python tools/glossify.py --check   report, change nothing

Puts a superscript "?" after the FIRST use of each glossary term on each page:

  a bad sector<sup>[?](Glossary#bad-sector "A sector that cannot be...")</sup>

The link title becomes a native browser tooltip, so hovering gives the short
definition without leaving the page. No JavaScript, which is the only thing that
works in a GitHub wiki.

This is why Glossary.md gives every term its own ### heading: GitHub generates
anchors from headings only, so bold terms could not be linked to. It also means
tools/check.py verifies every one of these links for free, against the same slug
rule GitHub uses.

FIRST USE PER PAGE, not every use -- marking all 60-odd occurrences of "sector"
would make the pages unreadable. The marker exists for a reader who does not
know the word, and one per page serves them.

The script is IDEMPOTENT: it strips existing markers before adding new ones, so
re-run it after editing any page. What it refuses to touch, and why:

  blockquotes and "quoted strings"   verbatim app strings; markup would break
                                     the promise that pages are checkable
                                     against the binary
  headings                           they generate anchors
  link text                          nested links do not render
  code spans, tables, image alt      literal or already dense
  PROPER_NOUNS in the script         "Sector Read Test" is the name of a page,
                                     not a use of the word "sector". Without
                                     this list the first draft marked the page
                                     title in its own opening sentence.

check.py needed one fix to support this: it now strips an optional link title
before resolving the target, which is standard markdown that it previously read
as part of the anchor. The fix is in both wikis' copies.


REAL SCREENSHOTS -- THE TWO EXCEPTIONS
--------------------------------------
Everything in this wiki is fabricated except two sets, both for good reason.

  images/export/*.png     the Export Log reports (see below)
  images/tray/tray-in-situ.png
                          Diskoria's icons on a real Windows 11 taskbar,
                          supplied and cropped by the author. It is the one
                          thing that cannot be synthesised: the taskbar is
                          Windows' surface, not Diskoria's. Shown at true size
                          beside a 4x NEAREST enlargement -- nearest, not
                          bilinear, so no pixel in the enlargement is invented.
                          The crop contains three icons and nothing else: no
                          clock, no other applications, no user name.

That capture also VALIDATED the icon transcription, which is why it is worth
keeping rather than just describing:

    measured, icons 1 and 2:  #27AE60 fill, #B4B4B4 stem outline
    transcribed temp_color(): #27AE60 for < 45 degC                  exact
    stem (220,220,220) @ alpha 200 over the #202020 taskbar:
        (220*200 + 32*55) / 255 = 179.4  ->  measured 180            +/-1

    The third icon is NOT a drive: it is the app's own tray icon, and it comes
    from assets/trayicon.ico -- a DIFFERENT asset from the assets/appicon2.ico
    shown on the About page. tray.rs:150-166.


THE EXPORT LOG REPORTS
----------------------
images/export/*.png are NOT fabricated. They are screenshots of the actual HTML
the app writes, which is the right call: the wiki documents that feature by
showing the document users receive, and a hand-drawn approximation of a report
would be a different document.

Nothing real is exposed. The reports are generated from the invented machine by
a headless flag, and the capture is of page content only -- no browser chrome,
no bookmarks, no file path:

  diskoria.exe --demo-export <dir>
      SMART-<drive>.html        one plain report per canned drive
      Performance-<drive>.html  the COMBINED report -- the same health tables
                                with a performance chart embedded above them,
                                which is what a sector test produces when you
                                answer "Include report" to the chart export.
                                Rendered 1920x920 and dark, exactly as
                                app.rs does it: 2x so the lightbox has real
                                detail to zoom, dark to match the report CSS.

  msedge --headless --disable-gpu --hide-scrollbars \
         --window-size=1040,1600 --screenshot=out.png file:///<dir>/<name>.html

Then crop the trailing blank page (the scratchpad has the snippet; it scans up
from the bottom for the last non-background row).

--demo-export is headless by design: it writes and returns before a window is
created, so it never reaches a real disk. The seam is
smart_health_page::report_html_for_demo, which calls the same build_report_html
the Export Log button does.


ACCURACY LOG
------------
SCAN, DON'T SQUINT. Everything below is either read from the source and then
confirmed by a pixel run-scan, or MEASURED because the source does not say.

Captures pinned with --demo-accent 8E44AD --demo-theme dark. The accent is read
live from DWM at runtime, so mockups MUST pin the same value or every
accent-derived colour shifts. 8E44AD is the app's own default,
ACCENT_PALETTE[0] "Waltz".

  NOTE, 1.7.3 -- what you pin is the STORED accent; what the app PAINTS is the
  theme's shade of it (theme.rs:206 theme_accent, app known-issues KI-62). Pin
  8E44AD and every accent-derived pixel on dark is #AE71C7. The Settings
  swatches and the hex field still show 8E44AD, and that is not a discrepancy --
  it is what the app does. theme.theme_accent reproduces the shading, and its
  output was checked channel-for-channel against the Rust for six colours in
  both themes.

Re-verified against fresh captures at the 1.7.3 release cut (below is that run).

CONFIRMED BY SCAN, matching theme.rs:
  TITLEBAR_H 32      vertical run at x=1200 is y 0..32
  SIDE_PANEL_W 240   row y=4: x 0..240 is #1C1C1C, then #2D2D2D
  NEWWIN_W 126       row y=4: x 1016..1142 accent-filled (#AE71C7)
  BTN_W 46           row y=4: x 1142..1280 = 138 = 3 x 46
  CONTROLS_W 264     strip starts at 1280-264 = 1016 exactly
  MAX_CONTENT_W 800  card spans x 384..1136 = 752 = 800 - 2*24
  CONTENT_MARGIN 24  content_x = 240 + (1040-800)/2 = 360
  nav row height 40, nav accent bar 6px wide
  dark: bg_pri #202020  bg_sec #2D2D2D  sb_bg #1C1C1C
        txt_pri #FFFFFF txt_sec #9E9E9E border #5A5A5A

  sb_bg was #252525 through 1.7.2. It moved to #1C1C1C in 1.7.3, along with
  SB_BG_L F9F9F9 -> EEEEEE, so the nav column reads as its own surface instead
  of the page with a seam in it.

FOUND BY SCAN, not in any token list:

  1. THE CAPTION STRIP IS #121212. The min/max/close trio sits on its own darker
     backing, not on the titlebar colour. chrome.rs:466-473 confirms
     from_rgb(18,18,18) in dark. Exactly the finding Simulacra made about its own
     #3A3A3A strip -- the same mistake was available here.

  2. THE "New Window" BUTTON IS ACCENT-FILLED, not neutral chrome
     (chrome.rs:401-422), lightened +20 per channel on hover, with a bottom-left
     corner radius of 8 so it forms the rounded left end of the controls pill.
     Its glyph and caption take txt_on_accent.

  3. SELECTED SIDEBAR NAV ROW -- the accent composited over sb_bg at the
     SOURCE alpha, 38/255 on dark and 30/255 on light
     (app.rs:4374-4381 from_rgba_premultiplied(accent, 38)), through
     theme.blend_raster. Exact, both channels and accents:
       over sb_bg #1C1C1C: accent #AE71C7 -> #483351   (captures/)
                           accent #3498DB -> #214058   (captures-foxtrot/)

     CORRECTED AT 1.7.3. This entry used to read "alpha ~0.128, composited in
     LINEAR light", with a note that the source's 0.149 was worse by a factor of
     five. The alpha was never the problem: THE GAMMA WAS. Diskoria has no GPU
     and no colour-managed compositor -- it writes pixels itself, and its
     rasterizer (lib.rs:2676-2686) linearises by SQUARING and encodes by
     SQUARE ROOT. Gamma 2.0, not the sRGB 2.4 curve core/colors.py:blend_linear
     implements. Compositing in 2.4 and then fitting an alpha to cancel the
     error is what produced 0.128, and it worked because it was fitted against
     one accent at one background.

     How it was caught: 1.7.3 changed BOTH operands -- sb_bg #252525 -> #1C1C1C
     and the accent 8E44AD -> its dark shade #AE71C7 (KI-62) -- and the fitted
     model came out 2 steps off in green. No alpha in 0.10..0.17 could fit the
     new measurement at all, which is the tell that the model, not the constant,
     was wrong. Gamma 2.0 at the source alpha then landed byte-exact on the first
     try, for two different accents.

     THE TRAP, still worth reading. An ordinary sRGB blend once reproduced the
     PURPLE measurement byte-exactly and was wrong anyway: it missed blue by 2
     and could not fit yellow at all -- yellow needs a NEGATIVE alpha, because
     its measured blue channel sits above both background and accent, which no
     single-background sRGB blend can produce. It also implied the row sat on
     bg_pri when the source says sb_bg. The lesson held; the fix at the time
     (blend_linear at a fitted alpha) was just one curve short. A model that fits
     one accent proves nothing -- check a second, which now costs one
     capture.ps1 run with -Accent.

     core/colors.py:blend_linear stays as it is: it is the correct sRGB-curve
     blend and Simulacra depends on it. Diskoria's rasterizer blend is
     app-specific and lives in theme.py, which is where the README rule puts it.

  4. text_on IS A THRESHOLD RULE, NOT MAX-CONTRAST. theme.rs:64-73 keeps white
     until its contrast against the accent falls below MIN_ON_ACCENT_CONTRAST =
     3.0, then switches to black. "Pick whichever contrasts more" gives a
     different answer for mid-tone accents and loses the intended
     white-on-purple look. Use core/colors.py:text_on_min, not text_on.

EGUI VERSION
  Diskoria is on egui 0.31, Simulacra on 0.29. Their style.rs defaults are
  IDENTICAL -- every Color32 constant and item_spacing/button_padding/
  interact_size match; only naming and typing changed (Rounding ->
  CornerRadius, f32 -> integer). Verified by diffing both crate sources:
    grep -o "Color32::[a-zA-Z_]*([0-9, ]*)" style.rs | sort | uniq -c
  So the 0.29 tables transfer. core/egui.py still keys by version, because the
  next bump is exactly when that stops being true.

HEAT RAMP
  Transcribed from app.rs sector_cell_color, NOT invented -- the mapping from
  latency to colour is the information the picture carries.
    Pending #3C3C3C  Bad #F44336  Slow #FFC107 (at or over SLOW_THRESHOLD_MS 200)
    Heat ramps (76,175,80) -> (15,50,18) across the run's own min..max, so the
    scale is calibrated per run and not comparable between drives.
  core/charts.py:HeatRamp.diskoria(); test_core.py checks it against a separate
  transcription of the Rust at 2001 points, including the `as u8` truncation.

  5. THE TRAY ICON IS A THERMOMETER, NOT A NUMBER. tray.rs:83-146 renders a
     32x32 thermometer -- bulb circle at (16,25) r=5, stem x=[14..18]
     y=[6..22] -- whose fill level maps 0-100 degC and whose colour comes from
     temp_color(): green <45, yellow <60, orange <70, red above, grey for no
     reading (drawn HALF full, so "unknown" cannot be read as "stone cold").
     An alerting drive's icon is replaced entirely by a solid block with a "!",
     white-on-red for critical and BLACK-on-yellow for warning -- the same
     contrast reasoning as txt_on_accent.

     This was written up wrong in the first draft of Tray-and-Flyout.md, which
     claimed the icon draws the temperature as a number. Corrected after reading
     tray.rs. scenes/tray.py transcribes both renderers, so the wiki's icons are
     the app's arithmetic at 4x rather than an artist's impression.

  6. SETTINGS' CARD ORDER is Theme, Accent, Monitoring, Test Results, Window,
     Updates -- each a card with its heading INSIDE it, not a grey label above.
     The first draft had Test Results and Monitoring the other way round. Also
     from the capture: the three monitoring sliders are not one colour --
     temperature-critical runs red while the other two take the accent.

  7. CARD GEOMETRY IS SOURCED NOW, NOT MEASURED. The app used to hand-compute
     every card height and there was no token to read, so radius and padding
     here were measured off captures. KI-18 replaced that with
     card.rs::CardLayout and moved the geometry into theme.rs, so theme.py cites
     the source: CARD_RADIUS 8, CARD_PAD 16, CARD_GAP 12.

     The measured radius and padding agreed. The GAP did not. This file drew a
     flat 18 between Settings cards; the app ran 15 between most of them and 27
     under Monitoring -- the inconsistency KI-18 existed to remove. It is a
     uniform 12 now, which is why settings-page.png got shorter and the Window
     card's subtitle came into frame.

     CardLayout takes its lead gap as CARD_GAP - item_spacing.y (12 - 3 = 9) and
     end() re-appends the 3, so frame-to-frame is exactly CARD_GAP. Do not add
     item_spacing on top of theme.CARD_GAP here.

  8. READ ERROR RATE'S RAW IS A PACKED RATE, NOT A COUNT. Seagate and WD put
     several fields in that 48-bit raw, so a healthy drive reports something
     like 120,202,145. KI-27 stopped the app reading it as a count -- it had
     been warning amber on every such drive -- and put the real value in
     demo.rs, so scenes/drive_health.py carries it too. Power-On Hours (09) is
     packed the same way (0xCEF0_0000_... with the hours in the low 32 bits);
     the app decodes it, so the displayed 14,226 is unchanged and the mockup
     needs no special case. Drive-Health.md gained a paragraph about this,
     because a reader told "the Raw value is the one you care about" will
     otherwise read 120 million as a dying drive.

  9. THE SIDEBAR MARK IS THE APP ICON NOW (1.7.0). The 240px sidebar used to
     draw applogo.png; app.rs FULL_SIDEBAR_USES_APP_ICON puts appicon2.png
     there instead, so all three nav forms carry one mark. draw_nav_header
     squares it to width - 2*pad = 220 with its top at TITLEBAR_H + 12 = 44.
     CONFIRMED: the sidebar's non-background rows run 44..263, exactly the 220
     the box reserves, and the selected nav row moved from 377..417 to
     384..424 with it.

     The wordmark below it is TEXT, sized by the app to the panel width:
     28 * (avail_w - 20) / width("Diskoria" at 28). This file drew a flat 38,
     a third narrower than what lands on screen (ink 147 wide against the
     app's 213). widgets.wordmark_size now reproduces the app's arithmetic;
     only the baseline stays MEASURED, because the app anchors on the galley
     box and Pillow on the ascender box.

     The rail and mobile-header forms (below 900px and 560px) are NOT
     photographed: the wiki documents the full-width window.

 10. NAV ROWS ARE ONE COLOUR, AND IN DARK THAT COLOUR IS WHITE. app.rs
     paint_nav_row hands the icon and the label the same colour, and selection
     is carried entirely by the tinted fill and the accent bar. This file drew
     txt_sec labels with an accent icon -- which no version of the app has ever
     done -- at 14 and 17px against the source's 15 and 18. Caught by putting a
     capture and a mockup side by side rather than by reading either alone.

     The greyed-out state is MEASURED at the pixels that render pure white when
     the row is live. The source says txt_pri.linear_multiply(0.35), a
     PREMULTIPLIED colour; neither an sRGB nor a linear composite of that alpha
     predicts what lands. theme.NAV_LOCKED_ALPHA is the fitted value, and it is
     fitted, not modelled. Every running-test scene passes `locked` -- the app
     dims the rows for the whole run.

     RE-MEASURED at 1.7.3: #616161 over the new #1C1C1C sidebar, alpha 0.284 ->
     0.304. It was #636363 over #252525. Because the number is a fit rather than
     a model, it moves with sb_bg and has to be re-measured whenever that does
     -- unlike entry 3, which is now modelled and needs nothing.

 11. THE ACCENT IS SHADED TO THE THEME (1.7.3, app known-issues KI-62). What
     --demo-accent pins is the STORED accent; Theme::new paints theme_accent()
     of it, lightening on dark and darkening on light until it clears the
     surface behind it -- 4.5 against the dark card, 3.0 against the light page,
     hue and saturation held. So a capture pinned at 8E44AD renders #AE71C7
     everywhere the accent appears, while the Settings swatches and the hex
     field still read 8E44AD. Both are correct; do not "fix" either to match the
     other.

     theme.theme_accent ports the app's arithmetic rather than baking in one
     result, including Rust's round-half-AWAY-from-zero (Python's round() is
     half-to-EVEN and would sit a step off on any channel landing on .5).
     Verified channel-for-channel against the Rust for Waltz, the stock Windows
     blue, Tango, Cha-Cha, white and Quickstep, in both themes.

 11. SETTINGS' THEME AND ACCENT ARE ONE CARD. "One frame, two titled sections"
     (app.rs:5077). This file drew two frames, which is what the KI-18 note
     about stale Settings captures was pointing at. widgets.card_stack now
     mirrors card.rs::CardLayout -- a plan of TITLE/ROW/GAP entries in the same
     order the app calls them, with the frame sized to fit -- so the card
     heights here are derived rather than hand-counted, the same fix KI-18 made
     in the app. CONFIRMED against the capture: 313/270/134 tall, gaps of 12,
     first card top at 52 (TITLEBAR_H + 20).

 12. THE SECTOR WRITE GATE WAS REDRAWN (KI-52). It is a title, four wrapped
     PARAGRAPHS and a full-width accent button -- no subtitle, no warning
     glyph, and no pre-broken lines: the fixed breaks ran off the right edge
     once the window could be narrower than the longest sentence, truncating
     the data-loss warning itself. The key paragraph is (231,76,60), the
     palette's Tango, not the result overlay's danger red.

 13. THE PRIMARY BUTTON IS 48 TALL, RADIUS 4, AND STOP IS #C42B1C.
     sector.rs / speed.rs / destructive.rs all paint the same button; this file
     had 46, radius 6, and the overlay's danger red. The stop red is
     CLOSE_HOVER_BG, the close button's -- the only red in the chrome.

 14. THE BENCHMARK PAGE PICKS A VOLUME, WITH ONE COMBO. This file drew a drive
     combo plus a volume row underneath; speed.rs has a single two-row combo
     whose entries are volumes ("C:\ — <model>") with free space as the neutral
     chip. The result tiles are 120 tall with the title centred at the top, the
     footnote (block size) centred at the bottom, and the value centred BETWEEN
     those two -- in MONOSPACE, because proportional digits let the four
     figures wander as they land. The progress card stacks label, bar,
     percentage, operation and throughput, all left aligned.

     While a test runs the combo is disabled and greys out, along with the
     refresh button beside it (add_enabled_ui(!any_test_running())).

STILL TO MEASURE (per page, during Phase 4)
  - sector-map cell size and gap at the drawn width
    (SECTOR_GRID_COLS 50, SECTOR_CELL_GAP 1, SECTOR_MAP_PAD 16 from source)
  - chart plot-area insets from egui_plot
  - the tray flyout: a separate window, needs its own capture pass


FAKE DATA
---------
One invented machine, defined in diskoria/src/demo.rs and reused everywhere:

  Disk 0  Aurora NX-1000 1TB   932 GB  NVMe SSD, GPT   C: Workstation
          healthy: 41 C, 4% wear, 100% spare, 2,137 h
  Disk 1  Meridian ST2000-CX   1.82 TB SATA HDD, GPT   D: Archive
          warning: 24 reallocated sectors, 8 pending, 14,226 h
          also carries the packed vendor raws a real Seagate reports --
          Read Error Rate 120,202,145 and a packed Power-On Hours (KI-27)
  Disk 2  Corvid Pocket 32GB    29 GB  USB Flash, MBR  E: FIELDKIT
          no SMART -- "SMART is not available over USB connections."

Disk 1 deliberately reports Windows predict-fail HEALTHY while its attributes
warn. That is real Windows behaviour and it is the discrepancy the Drive Health
page exists to explain, so the wiki needs a drive that shows it.

The Sector Write Test defaults to disk 2, the USB stick. A wiki screenshot of
the destructive test aimed at the machine's system drive teaches the wrong
reflex.
