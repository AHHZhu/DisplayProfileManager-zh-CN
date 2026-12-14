param(
  [Parameter(Mandatory=$true)][string]$ZipPath,
  [string]$TargetDir = 'D:\APP\Display Profile Manager 中文版'
)
$ErrorActionPreference = 'Stop'

Write-Host '== 显示配置管理器 中文版 安装 ==' -ForegroundColor Cyan

# 1. 退出正在运行的程序
$running = Get-Process DisplayProfileManager -ErrorAction SilentlyContinue
if ($running) {
  Write-Host '正在退出已运行的程序...'
  $running | Stop-Process -Force
  Start-Sleep -Seconds 1
}

# 2. 解压到临时目录
$tmp = Join-Path $env:TEMP ('dpm-zh-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
Expand-Archive -Path $ZipPath -DestinationPath $tmp -Force

# 3. 覆盖到目标目录
New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
Copy-Item -Path (Join-Path $tmp '*') -Destination $TargetDir -Recurse -Force
Remove-Item -Recurse -Force $tmp

# 4. 创建桌面快捷方式
$desktop = [Environment]::GetFolderPath('Desktop')
$WshShell = New-Object -ComObject WScript.Shell
$lnk = Join-Path $desktop '显示配置管理器 中文版.lnk'
$shortcut = $WshShell.CreateShortcut($lnk)
$shortcut.TargetPath = Join-Path $TargetDir 'DisplayProfileManager.exe'
$shortcut.WorkingDirectory = $TargetDir
$shortcut.Description = '显示配置管理器 · 中文版'
$shortcut.Save()

Write-Host "安装完成: $TargetDir" -ForegroundColor Green
Write-Host '桌面快捷方式已创建。'
