Add-Type -AssemblyName System.Drawing
$dir = "C:\Users\James E. Petts\Documents\Development\Simutrans\PakBritain sources\Git Blends\Pak128.Britain-blends\citycars\handoff-assets\anglia-refs"
$files = Get-ChildItem $dir -File -Include *.jpg,*.png -Recurse | Sort-Object Name
$cols = 6
$cellw = 300
$cellh = 220
$rows = [math]::Ceiling($files.Count / $cols)
$sheet = New-Object System.Drawing.Bitmap ($cols * $cellw), ($rows * $cellh)
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::White)
$g.InterpolationMode = 'HighQualityBicubic'
$f = New-Object System.Drawing.Font 'Arial', 9
$i = 0
foreach ($file in $files) {
    $c = $i % $cols
    $r = [math]::Floor($i / $cols)
    try {
        $img = [System.Drawing.Image]::FromFile($file.FullName)
        $scale = [math]::Min(($cellw - 10) / $img.Width, ($cellh - 26) / $img.Height)
        $w = [int]($img.Width * $scale); $h = [int]($img.Height * $scale)
        $x = $c * $cellw + [int](($cellw - $w) / 2)
        $y = $r * $cellh + 20
        $g.DrawImage($img, $x, $y, $w, $h)
        $g.DrawString("$i  $($file.Name)", $f, [System.Drawing.Brushes]::Black, ($c * $cellw + 3), ($r * $cellh + 3))
        $img.Dispose()
    } catch { }
    $i++
}
$out = "C:\Users\James E. Petts\Documents\Development\Simutrans\PakBritain sources\ai\temp\sheet-all-105e.png"
$sheet.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $sheet.Dispose()
Write-Output "WROTE $out  ($($files.Count) files)"
