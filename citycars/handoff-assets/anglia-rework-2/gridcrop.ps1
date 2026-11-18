param(
  [string]$In,
  [string]$Out,
  [int]$X, [int]$Y, [int]$W, [int]$H,
  [double]$Zoom = 1.0,
  [int]$Grid = 100
)
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Image]::FromFile($In)
Write-Output "SOURCE $($img.Width)x$($img.Height)"
$crop = New-Object System.Drawing.Bitmap $W, $H
$g = [System.Drawing.Graphics]::FromImage($crop)
$g.DrawImage($img, (New-Object System.Drawing.Rectangle 0,0,$W,$H), (New-Object System.Drawing.Rectangle $X,$Y,$W,$H), [System.Drawing.GraphicsUnit]::Pixel)
$g.Dispose()
$ow = [int]($W * $Zoom); $oh = [int]($H * $Zoom)
$big = New-Object System.Drawing.Bitmap $ow, $oh
$g2 = [System.Drawing.Graphics]::FromImage($big)
$g2.InterpolationMode = 'HighQualityBicubic'
$g2.DrawImage($crop, 0, 0, $ow, $oh)

$penMajor = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(220,255,0,0)), 1
$penMinor = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(70,255,0,0)), 1
$font = New-Object System.Drawing.Font 'Consolas', 10, ([System.Drawing.FontStyle]::Bold)
$brush = [System.Drawing.Brushes]::Yellow
$label = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(230,0,0,0))

# vertical lines at absolute source X multiples of Grid
$startX = [math]::Ceiling($X / $Grid) * $Grid
for ($sx = $startX; $sx -lt ($X + $W); $sx += $Grid) {
    $dx = ($sx - $X) * $Zoom
    $g2.DrawLine($penMajor, [int]$dx, 0, [int]$dx, $oh)
    $g2.FillRectangle($label, [int]$dx + 1, 1, 46, 16)
    $g2.DrawString("$sx", $font, $brush, [int]$dx + 2, 1)
}
# minor lines
$startXm = [math]::Ceiling($X / ($Grid/5)) * ($Grid/5)
for ($sx = $startXm; $sx -lt ($X + $W); $sx += ($Grid/5)) {
    if ($sx % $Grid -eq 0) { continue }
    $dx = ($sx - $X) * $Zoom
    $g2.DrawLine($penMinor, [int]$dx, 0, [int]$dx, $oh)
}
$startY = [math]::Ceiling($Y / $Grid) * $Grid
foreach ($sy in ($startY..($Y + $H) | Where-Object { $_ % $Grid -eq 0 })) {
    $dy = ($sy - $Y) * $Zoom
    $g2.DrawLine($penMajor, 0, [int]$dy, $ow, [int]$dy)
    $g2.FillRectangle($label, 1, [int]$dy + 1, 52, 16)
    $g2.DrawString("$sy", $font, $brush, 2, [int]$dy + 1)
}
$startYm = [math]::Ceiling($Y / ($Grid/5)) * ($Grid/5)
for ($sy = $startYm; $sy -lt ($Y + $H); $sy += ($Grid/5)) {
    if ($sy % $Grid -eq 0) { continue }
    $dy = ($sy - $Y) * $Zoom
    $g2.DrawLine($penMinor, 0, [int]$dy, $ow, [int]$dy)
}
$g2.Dispose()
$big.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$big.Dispose(); $crop.Dispose(); $img.Dispose()
Write-Output "WROTE $Out ${ow}x${oh} grid=$Grid source px"
