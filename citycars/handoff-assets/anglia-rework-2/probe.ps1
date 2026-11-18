param(
  [string]$In,
  [int]$X0, [int]$Y0, [int]$W, [int]$H,
  [string]$Mode = "green",
  [int]$Step = 25
)
Add-Type -AssemblyName System.Drawing
$bmp = New-Object System.Drawing.Bitmap $In
Write-Output "IMAGE $($bmp.Width)x$($bmp.Height)  window X$X0..$($X0+$W) Y$Y0..$($Y0+$H)"

function Test-Px($r,$g,$b) {
    switch ($Mode) {
        "green" {
            # medium green body paint: green channel dominant, not too bright, not too dark
            return ($g -gt 70 -and $g -lt 210 -and ($g - $r) -gt 12 -and ($g - $b) -gt 8)
        }
        "cream" {
            return ($r -gt 150 -and $g -gt 145 -and $b -gt 120 -and ([math]::Abs($r-$g) -lt 30) -and ($r - $b) -lt 60 -and ($r - $b) -gt 0)
        }
        "body" {
            # any paint/glass/chrome belonging to the car: exclude road greens/browns
            return ($g -gt 70 -and $g -lt 215 -and ($g - $r) -gt 12 -and ($g - $b) -gt 8)
        }
        "dark" {
            return ($r -lt 55 -and $g -lt 55 -and $b -lt 55)
        }
    }
    return $false
}

Write-Output ("x`t" + "topGreen`t" + "botGreen`t" + "topCream`t" + "botCream")
for ($x = $X0; $x -lt ($X0 + $W); $x += $Step) {
    $tg = -1; $bg = -1; $tc = -1; $bc = -1
    for ($y = $Y0; $y -lt ($Y0 + $H); $y++) {
        $c = $bmp.GetPixel($x, $y)
        if (Test-Px $c.R $c.G $c.B) { if ($tg -lt 0) { $tg = $y }; $bg = $y }
    }
    Write-Output ("{0}`t{1}`t{2}`t{3}`t{4}" -f $x, $tg, $bg, $tc, $bc)
}
$bmp.Dispose()
