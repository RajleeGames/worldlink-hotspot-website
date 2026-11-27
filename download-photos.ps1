param([switch]$Force)
$ErrorActionPreference = 'Stop'
$folder = Join-Path $PSScriptRoot 'static\images\photos'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$photos = @{
  'eap110-outdoor.jpg' = 'https://static.tp-link.com/EAP110-1_1478687268408h.jpg'
  'mikrotik-hex.webp' = 'https://cdn.mikrotik.com/web-assets/rb_images/1405_lg.webp'
  'eap225-front.jpg' = 'https://static.tp-link.com/upload/image-line/EAP225-Outdoor_UN_3.2_Overview_01_normal_20251029071341d.jpg'
  'eap225-angle.jpg' = 'https://static.tp-link.com/upload/image-line/EAP225-Outdoor_UN_3.2_Overview_02_normal_20251029071353m.jpg'
}
foreach ($name in $photos.Keys) {
  $file = Join-Path $folder $name
  if ((Test-Path -LiteralPath $file) -and -not $Force) { Write-Host "Keeping existing $name"; continue }
  $tmp = "$file.download"
  try {
    Invoke-WebRequest -Uri $photos[$name] -OutFile $tmp -UseBasicParsing -TimeoutSec 45 -Headers @{'User-Agent'='Mozilla/5.0'}
    $bytes = [System.IO.File]::ReadAllBytes($tmp)
    if ($bytes.Length -lt 1024) { throw 'Image too small.' }
    if ($name.EndsWith('.webp')) {
      if ([Text.Encoding]::ASCII.GetString($bytes,0,4) -ne 'RIFF' -or [Text.Encoding]::ASCII.GetString($bytes,8,4) -ne 'WEBP') { throw 'Not a WebP image.' }
    } elseif ($bytes[0] -ne 255 -or $bytes[1] -ne 216) { throw 'Not a JPEG image.' }
    Move-Item -LiteralPath $tmp -Destination $file -Force
    Write-Host "Downloaded $name ($($bytes.Length) bytes)" -ForegroundColor Green
  } catch {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
    Write-Warning "Could not download ${name}: $_. The catalogue will show an unavailable-photo label until a photo is uploaded."
  }
}
