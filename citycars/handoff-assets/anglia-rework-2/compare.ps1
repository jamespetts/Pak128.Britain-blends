param(
  [string]$A, [int]$AX, [int]$AY, [int]$AW, [int]$AH,
  [string]$B, [int]$BX, [int]$BY, [int]$BW, [int]$BH,
  [string]$Out, [int]$Width = 1000
)
Add-Type -AssemblyName System.Drawing
$ia = [System.Drawing.Image]::FromFile((Resolve-Path $A))
$cropA = New-Object System.Drawing.Bitmap $AW, $AH
$ga = [System.Drawing.Graphics]::FromImage($cropA)
$ga.DrawImage($ia, (New-Object System.Drawing.Rectangle 0,0,$AW,$AH), (New-Object System.Drawing.Rectangle $AX,$AY,$AW,$AH), [System.Drawing.GraphicsUnit]::Pixel)
$ga.Dispose(); $ia.Dispose()

$ib = [System.Drawing.Image]::FromFile((Resolve-Path $B))
$cropB = New-Object System.Drawing.Bitmap $BW, $BH
$gb = [System.Drawing.Graphics]::FromImage($cropB)
$gb.DrawImage($ib, (New-Object System.Drawing.Rectangle 0,0,$BW,$BH), (New-Object System.Drawing.Rectangle $BX,$BY,$BW,$BH), [System.Drawing.GraphicsUnit]::Pixel)
$gb.Dispose(); $ib.Dispose()

$ha = [int]($AH * $Width / $AW)
$hb = [int]($BH * $Width / $BW)
$gap = 20
$sheet = New-Object System.Drawing.Bitmap $Width, ($ha + $hb + $gap * 3)
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::FromArgb(25,25,25))
$g.InterpolationMode = 'HighQualityBicubic'
$g.DrawImage([System.Drawing.Image]$cropA, (New-Object System.Drawing.Rectangle 0, $gap, $Width, $ha))
$g.DrawImage([System.Drawing.Image]$cropB, (New-Object System.Drawing.Rectangle 0, ($gap*2 + $ha), $Width, $hb))
$f = New-Object System.Drawing.Font 'Consolas', 13, ([System.Drawing.FontStyle]::Bold)
$g.DrawString("A  reference photograph", $f, [System.Drawing.Brushes]::Yellow, 6, ($gap + 3))
$g.DrawString("B  model render", $f, [System.Drawing.Brushes]::Cyan, 6, ($gap*2 + $ha + 3))
$g.Dispose()
$sheet.Save((Resolve-Path -LiteralPath (Split-Path $Out -Parent)).Path + "\" + (Split-Path $Out -Leaf), [System.Drawing.Imaging.ImageFormat]::Png)
$sheet.Dispose(); $cropA.Dispose(); $cropB.Dispose()
Write-Output "WROTE $Out A:${Width}x${ha} B:${Width}x${hb}"
