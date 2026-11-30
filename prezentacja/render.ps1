param([string]$OutDir = "podglad")
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$pptx = Join-Path $here "MELON_seminarium.pptx"
$out = Join-Path $here $OutDir
New-Item -ItemType Directory -Force -Path $out | Out-Null

$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($pptx, $true, $false, $false)
foreach ($slide in $pres.Slides) {
    $slide.Export((Join-Path $out ("slajd_{0:D2}.png" -f $slide.SlideIndex)), "PNG", 1600, 900)
}
try {
    $pres.SaveAs((Join-Path $here "MELON_seminarium.pdf"), 32)
} catch {
    Write-Warning "Nie zapisano PDF (plik jest prawdopodobnie otwarty): $_"
}
$pres.Close()
if ($app.Presentations.Count -eq 0) { $app.Quit() }
