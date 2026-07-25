# Diskoria reference-capture script.
#
# Launch, settle, PrintWindow, close. No synthetic clicks, no keystrokes --
# the app is driven entirely by its --page / --demo-* flags (see src/demo.rs).
#
# PrintWindow with PW_RENDERFULLCONTENT, not a screen grab: a screen grab puts
# the taskbar over the bottom of the window and depends on z-order.
#
# A dev build made with DISKORIA_SKIP_RESOURCE=1 carries no admin manifest, so
# this script needs no elevation. Against a manifested (release) exe, run this
# script elevated or PrintWindow against the elevated window fails.
#
#   .\capture.ps1 -Exe <path> -Out <dir> [-Only <name>]

param(
  [string]$Exe = "$HOME\diskoria\diskoria\target\debug\diskoria.exe",
  [string]$Out = "$PSScriptRoot\captures",
  [string]$Only = "",
  # Wide enough to exercise MAX_CONTENT_W (800): the content pane caps and
  # centres, which the default ~800px window never shows.
  [int]$Width = 1280,
  [int]$Height = 860,
  # Pinned so a capture is reproducible off this machine. #8E44AD is the app's
  # own default accent (ACCENT_PALETTE[0], "Waltz"); by default Diskoria reads
  # the accent live from DWM, which would bake the host's colour into the wiki.
  [string]$Accent = "8E44AD",
  [ValidateSet("dark", "light")][string]$Theme = "dark"
)

$ErrorActionPreference = 'Stop'

Add-Type -TypeDefinition @'
using System;
using System.Drawing;
using System.Runtime.InteropServices;

public static class Cap {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }

  // SWP_NOZORDER | SWP_NOACTIVATE. A resize, not an input event -- the app is
  // still driven only by its command line.
  public static void Resize(IntPtr h, int w, int hh) {
    SetWindowPos(h, IntPtr.Zero, 0, 0, w, hh, 0x0004 | 0x0010);
  }

  // PW_RENDERFULLCONTENT (0x2) -- required for a composited/layered window.
  public static Bitmap Grab(IntPtr hwnd) {
    RECT r; if (!GetWindowRect(hwnd, out r)) return null;
    int w = r.R - r.L, h = r.B - r.T;
    if (w < 600 || h < 400) return null;   // the transient window winit shows first
    var bmp = new Bitmap(w, h);
    using (var g = Graphics.FromImage(bmp)) {
      IntPtr hdc = g.GetHdc();
      bool ok = PrintWindow(hwnd, hdc, 0x2);
      g.ReleaseHdc(hdc);
      if (!ok) { bmp.Dispose(); return null; }
    }
    return bmp;
  }
}
'@ -ReferencedAssemblies System.Drawing, System.Drawing.Primitives

# name = the flags it is captured with. One scene per line.
$scenes = [ordered]@{
  'drive-health-nvme'      = '--page drive-health --demo-drive 0'
  'drive-health-sata-warn' = '--page drive-health --demo-drive 1'
  'drive-health-usb-nosmart' = '--page drive-health --demo-drive 2'
  'drive-health-history'   = '--page drive-health --demo-drive 1 --demo-alert'
  'sector-read-idle'       = '--page sector-read --demo-drives'
  'sector-read-heatmap'    = '--page sector-read --demo-progress --demo-heatmap'
  'sector-read-chart'      = '--page sector-read --demo-progress --demo-chart'
  'sector-read-stop'       = '--page sector-read --demo-progress --demo-heatmap --demo-confirm'
  'sector-read-pass'       = '--page sector-read --demo-heatmap --demo-result pass'
  'sector-read-fail'       = '--page sector-read --demo-heatmap --demo-result fail'
  # Every scene must carry at least one --demo-* flag. Without one the app is
  # not in demo mode, so it joins the single-instance guard and hands off to
  # (or is killed by) the previous scene's instance instead of drawing.
  'sector-write-gate'      = '--page sector-write --demo-drives'
  'sector-write-confirm'   = '--page sector-write --demo-confirm'
  'sector-write-heatmap'   = '--page sector-write --demo-progress --demo-heatmap'
  'benchmark-idle'         = '--page benchmark --demo-drives'
  'benchmark-progress'     = '--page benchmark --demo-progress'
  'benchmark-complete'     = '--page benchmark --demo-result'
  'about'                  = '--page about --demo-drives'
  'settings'               = '--page settings --demo-drives'
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null
if (-not (Test-Path $Exe)) { throw "exe not found: $Exe" }

# This script launches the exe directly and never builds. Captures taken against
# a stale binary silently show old data -- which cost one debugging round already.
$src = Get-ChildItem "$HOME\diskoria\diskoria\src" -Recurse -Filter *.rs |
       Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($src -and $src.LastWriteTime -gt (Get-Item $Exe).LastWriteTime) {
  throw "$($src.Name) is newer than the exe -- run 'DISKORIA_SKIP_RESOURCE=1 cargo build' first"
}

foreach ($name in $scenes.Keys) {
  if ($Only -and $name -ne $Only) { continue }
  $args = "$($scenes[$name]) --demo-accent $Accent --demo-theme $Theme"
  $p = Start-Process -FilePath $Exe -ArgumentList $args -PassThru
  try {
    $bmp = $null
    $sized = $false
    # Settle, then retry: winit shows a tiny window before it sizes the real one.
    for ($i = 0; $i -lt 24 -and -not $bmp; $i++) {
      Start-Sleep -Milliseconds 250
      $p.Refresh()
      if ($p.HasExited) { break }
      $h = $p.MainWindowHandle
      if ($h -and $h -ne [IntPtr]::Zero -and [Cap]::IsWindowVisible($h)) {
        if (-not $sized) { [Cap]::Resize($h, $Width, $Height); $sized = $true; continue }
        if ($i -ge 10) { $bmp = [Cap]::Grab($h) }
      }
    }
    if ($bmp) {
      $path = Join-Path $Out "$name.png"
      $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
      $bmp.Dispose()
      Write-Output "ok    $name  ($args)"
    } else {
      Write-Output "FAIL  $name  ($args)"
    }
  } finally {
    if (-not $p.HasExited) { $p.Kill() }
    $p.WaitForExit(3000) | Out-Null
  }
}
