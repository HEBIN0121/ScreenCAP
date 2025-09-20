$ErrorActionPreference = "Stop"

$dest = Join-Path (Resolve-Path ..) "third_party"
if (-not (Test-Path $dest)) { New-Item -ItemType Directory -Path $dest | Out-Null }

# 使用有效的下载链接
$url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
$zipPath = Join-Path $env:TEMP "ffmpeg_download.zip"

Write-Host "Downloading ffmpeg ZIP..."
try {
    Invoke-WebRequest -Uri $url -OutFile $zipPath -UseBasicParsing | Out-Null
}
catch {
    Write-Host "下载失败，尝试备用链接..."
    # 备用链接
    $url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    Invoke-WebRequest -Uri $url -OutFile $zipPath -UseBasicParsing | Out-Null
}

Write-Host "Extracting ZIP..."
$tmpExtract = Join-Path $env:TEMP "ffmpeg_extract_$(Get-Random)"
if (Test-Path $tmpExtract) { Remove-Item -Recurse -Force $tmpExtract }
New-Item -ItemType Directory -Path $tmpExtract | Out-Null
Expand-Archive -Path $zipPath -DestinationPath $tmpExtract -Force

# 根据不同的压缩包结构调整文件夹匹配
$folder = Get-ChildItem $tmpExtract -Directory | Where-Object { 
    $_.Name -like "ffmpeg-*" -or $_.Name -like "ffmpeg-master-*" 
} | Select-Object -First 1

if ($null -eq $folder) { 
    Write-Host "提取的内容:"
    Get-ChildItem $tmpExtract
    throw "Extracted ffmpeg folder not found." 
}

$target = Join-Path $dest "ffmpeg"
if (Test-Path $target) { Remove-Item -Recurse -Force $target }
Move-Item $folder.FullName $target

Remove-Item -Force $zipPath
Remove-Item -Recurse -Force $tmpExtract

Write-Host "ffmpeg is at third_party\ffmpeg\bin\ffmpeg.exe"
Write-Host "下载和安装完成！"



