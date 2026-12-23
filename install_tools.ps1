$tempDir = "D:\Project\temp_cmdline"
$zipPath = "$tempDir\tools.zip"
$extractDir = "$tempDir\extracted"
$sdkCmdLineToolsLatest = "C:\Users\ASUS\AppData\Local\Android\Sdk\cmdline-tools\latest"

# 1. Create temp dirs
New-Item -ItemType Directory -Force -Path $tempDir
New-Item -ItemType Directory -Force -Path $extractDir
New-Item -ItemType Directory -Force -Path $sdkCmdLineToolsLatest

# 2. Download ZIP
Write-Host "Downloading Android Command-line Tools..."
Invoke-WebRequest -Uri "https://dl.google.com/android/repository/commandlinetools-win-15859902_latest.zip" -OutFile $zipPath

# 3. Extract ZIP
Write-Host "Extracting..."
Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force

# 4. Move contents
Write-Host "Installing to Android SDK..."
Move-Item -Path "$extractDir\cmdline-tools\*" -Destination $sdkCmdLineToolsLatest -Force

# 5. Clean up temp
Write-Host "Cleaning up temp files..."
Remove-Item -Path $tempDir -Recurse -Force
Write-Host "Installation Complete!"
