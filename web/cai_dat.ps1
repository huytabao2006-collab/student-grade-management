# Cài đặt một lần: tải MySQL 8.0 bản chạy trực tiếp (không cần quyền quản trị), tạo môi trường Python, tạo CSDL.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = 'Tls12'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$goc = if ($env:QLD_THU_MUC) { $env:QLD_THU_MUC } else { "$env:LOCALAPPDATA\QLDiem" }
$ban = '8.0.44'
New-Item -ItemType Directory -Force $goc | Out-Null

if (-not (Test-Path "$goc\mysql\bin\mysqld.exe")) {
    Write-Host "Đang tải MySQL $ban (khoảng 235 MB)..."
    $zip = "$goc\mysql.zip"; $tam = "$goc\mysql_tam"
    try { Invoke-WebRequest "https://cdn.mysql.com/Downloads/MySQL-8.0/mysql-$ban-winx64.zip" -OutFile $zip -UseBasicParsing }
    catch { Invoke-WebRequest "https://cdn.mysql.com/archives/mysql-8.0/mysql-$ban-winx64.zip" -OutFile $zip -UseBasicParsing }
    Write-Host 'Đang giải nén...'
    Expand-Archive $zip $tam -Force
    $bo = "$tam\mysql-$ban-winx64"
    $ky = Get-AuthenticodeSignature "$bo\bin\mysqld.exe"
    if ($ky.Status -ne 'Valid' -or $ky.SignerCertificate.Subject -notmatch 'Oracle') { throw 'Tệp MySQL tải về không có chữ ký hợp lệ của Oracle.' }
    Move-Item $bo "$goc\mysql"
    Remove-Item $zip; Remove-Item $tam -Recurse
}
$py = "$goc\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw 'Chưa có Python. Hãy cài Python 3.12 trở lên từ python.org (chọn "Add python.exe to PATH") rồi chạy lại.' }
    Write-Host 'Đang tạo môi trường Python...'
    python -m venv "$goc\venv"
}
& $py -m pip install -q --disable-pip-version-check -r "$PSScriptRoot\requirements.txt"
if ($LASTEXITCODE) { throw 'Cài thư viện Python không thành công.' }
$env:PYTHONUTF8 = 1
& $py "$PSScriptRoot\cong_cu.py" cai-dat
if ($LASTEXITCODE) { throw 'Tạo cơ sở dữ liệu không thành công.' }