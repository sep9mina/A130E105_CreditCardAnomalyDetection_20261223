# 執行過程完整指令與結果記錄

> 記錄時間：2026-12-23  
> 執行環境：Windows PowerShell 5.1  
> 工作目錄：`D:\A130E105_AGY`

---

## 步驟 1：檢查 Python 安裝、執行檔、套件目錄、已安裝套件與工作區內容

### 執行指令

```powershell
Write-Output "=== PY LAUNCHER ==="
if (Get-Command py -ErrorAction SilentlyContinue) { py -0p } else { Write-Output "py launcher not found" }

Write-Output "=== WHERE PYTHON / PIP / CONDA / UV ==="
Get-Command python*, pip*, conda*, uv*, poetry* -All -ErrorAction SilentlyContinue | Select-Object Name, CommandType, Source | Format-Table -AutoSize

Write-Output "=== CHECK WORKSPACE / COMMON LOCATIONS ==="
Get-ChildItem -Path "D:\A130E105_AGY" -Force -ErrorAction SilentlyContinue | Select-Object Name, Mode

Write-Output "=== PYTHON INFO & SITES ==="
$pyExes = @()
if (Get-Command python -ErrorAction SilentlyContinue) { $pyExes += (Get-Command python -All | Where-Object { $_.Source -like "*.exe" } | Select-Object -ExpandProperty Source) }
if (Get-Command py -ErrorAction SilentlyContinue) {
    $lines = py -0p 2>$null
    foreach ($l in $lines) {
        if ($l -match '([A-Za-z]:\\.+?python\.exe)') { $pyExes += $matches[1].Trim() }
    }
}
$pyExes = $pyExes | Where-Object { $_ -and $_ -notlike "*WindowsApps*" } | Select-Object -Unique

if ($pyExes.Count -eq 0) {
    Write-Output "No non-WindowsApps python.exe found via PATH or py launcher."
    $common = @(
        "$env:LOCALAPPDATA\Programs\Python\*\python.exe",
        "C:\Python*\python.exe",
        "C:\Program Files\Python*\python.exe",
        "C:\ProgramData\Anaconda*\python.exe",
        "C:\ProgramData\Miniconda*\python.exe",
        "$env:USERPROFILE\Anaconda*\python.exe",
        "$env:USERPROFILE\Miniconda*\python.exe",
        "$env:USERPROFILE\miniconda*\python.exe",
        "$env:USERPROFILE\.venv\Scripts\python.exe",
        "D:\Python*\python.exe",
        "D:\Anaconda*\python.exe",
        "D:\Miniconda*\python.exe"
    )
    $pyExes = Get-Item $common -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName -Unique
}

foreach ($exe in $pyExes) {
    Write-Output "`n--- EXECUTABLE: $exe ---"
    & $exe -c "import sys, site, os; print('Version:', sys.version); print('Executable:', sys.executable); print('Prefix:', sys.prefix); print('BasePrefix:', sys.base_prefix); print('SitePackages:', site.getsitepackages()); print('UserSite:', site.getusersitepackages()); print('ScriptsDirs:', [os.path.join(sys.prefix, 'Scripts'), os.path.join(os.path.dirname(site.getusersitepackages()), 'Scripts')])"
    Write-Output "--- PACKAGES ---"
    & $exe -m pip list 2>&1
    Write-Output "--- SCRIPTS EXECUTABLES ---"
    $scriptsDir = Join-Path (Split-Path $exe -Parent) "Scripts"
    if (Test-Path $scriptsDir) {
        Get-ChildItem $scriptsDir -File | Select-Object Name, FullName | Format-Table -AutoSize
    }
}
```

### 執行結果（Exit code: `0`）

```text
=== PY LAUNCHER ===
Installed Pythons found by C:\Windows\py.exe Launcher for Windows *


 -3.10-64       C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe=== WHERE PYTHON / PIP / CONDA / UV ===

Name        CommandType Source                                                                     
----        ----------- ------                                                                     
pip.exe     Application C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip.exe    
pip3.10.exe Application C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.10.exe
pip3.exe    Application C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.exe   
python.exe  Application C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe         
python.exe  Application C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\python.exe             
python3.exe Application C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\python3.exe            
pythonw.exe Application C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\pythonw.exe        


=== CHECK WORKSPACE / COMMON LOCATIONS ===

Version: 3.10.6 (tags/v3.10.6:9c7b4bd, Aug  1 2022, 21:53:49) [MSC v.1932 64 bit (AMD64)]
Executable: C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe
Prefix: C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310
BasePrefix: C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310
SitePackages: ['C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python\\Python310', 'C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python\\Python310\\lib\\site-packages']
UserSite: C:\Users\KSUEDU\AppData\Roaming\Python\Python310\site-packages
ScriptsDirs: ['C:\\Users\\KSUEDU\\AppData\\Local\\Programs\\Python\\Python310\\Scripts', 'C:\\Users\\KSUEDU\\AppData\\Roaming\\Python\\Python310\\Scripts']
Package    Version
---------- -------
pip        22.2.1
setuptools 63.2.0
Name           Mode  
----           ----  
creditcard.csv -a----
=== PYTHON INFO & SITES ===

--- EXECUTABLE: C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe ---
--- PACKAGES ---
python.exe : 
At line:44 char:5
+     & $exe -m pip list 2>&1
+     ~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: (:String) [], RemoteException
    + FullyQualifiedErrorId : NativeCommandError
 
[notice] A new release of pip available: 22.2.1 -> 26.3.1
[notice] To update, run: python.exe -m pip install --upgrade pip
--- SCRIPTS EXECUTABLES ---



Name        FullName                                                                   
----        --------                                                                   
pip.exe     C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip.exe    
pip3.10.exe C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.10.exe
pip3.exe    C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.exe   
```

> 備註：部分輸出順序交叉是由於 PowerShell 管線緩衝與外部程式標準輸出（stdout）/ 標準錯誤（stderr）合併顯示所致；`pip list` 的 `[notice]` 訊息由 stderr 輸出，因此經 `2>&1` 後被 PowerShell 包裝為 `NativeCommandError` 提示。

---

## 步驟 2：檢查系統中是否另有其他 Python / Conda 環境

### 執行指令

```powershell
$patterns = @(
    "C:\Python*\python.exe",
    "C:\Program Files\Python*\python.exe",
    "C:\Program Files (x86)\Python*\python.exe",
    "C:\ProgramData\Anaconda*\python.exe",
    "C:\ProgramData\Miniconda*\python.exe",
    "C:\ProgramData\anaconda*\python.exe",
    "C:\ProgramData\miniconda*\python.exe",
    "C:\ProgramData\mambaforge*\python.exe",
    "C:\ProgramData\miniforge*\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\*\python.exe",
    "$env:LOCALAPPDATA\anaconda*\python.exe",
    "$env:LOCALAPPDATA\miniconda*\python.exe",
    "$env:USERPROFILE\anaconda*\python.exe",
    "$env:USERPROFILE\miniconda*\python.exe",
    "$env:USERPROFILE\mambaforge*\python.exe",
    "$env:USERPROFILE\miniforge*\python.exe",
    "$env:USERPROFILE\.conda\envs\*\python.exe",
    "D:\Python*\python.exe",
    "D:\Anaconda*\python.exe",
    "D:\Miniconda*\python.exe",
    "D:\anaconda*\python.exe",
    "D:\miniconda*\python.exe",
    "C:\Users\KSUEDU\AppData\Local\Programs\*\python.exe",
    "C:\Users\KSUEDU\AppData\Roaming\Python\Python*\Scripts\*"
)
Write-Output "=== OTHER LOCATIONS ==="
Get-Item $patterns -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName -Unique

Write-Output "=== USER ROAMING PYTHON ==="
if (Test-Path "$env:APPDATA\Python") {
    Get-ChildItem "$env:APPDATA\Python" -Depth 2 -ErrorAction SilentlyContinue | Select-Object FullName
} else {
    Write-Output "Not found: $env:APPDATA\Python"
}

Write-Output "=== TOP LEVEL C:\ AND D:\ ==="
Get-ChildItem C:\, D:\ -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder|uv' } | Select-Object FullName

Write-Output "=== PROGRAMDATA CONDA/PYTHON ==="
Get-ChildItem C:\ProgramData -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder' } | Select-Object FullName

Write-Output "=== LOCALAPPDATA PROGRAMS ==="
Get-ChildItem "$env:LOCALAPPDATA\Programs" -Directory -ErrorAction SilentlyContinue | Select-Object FullName

Write-Output "=== SITE-PACKAGES CHECK ==="
Get-ChildItem "C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Lib\site-packages" -ErrorAction SilentlyContinue | Select-Object Name

Write-Output "=== CHECK CONDA ENVS / USERPROFILE DOTS ==="
Get-ChildItem $env:USERPROFILE -Force -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'py|conda|mamba|venv|jupyter|spyder|uv|pip|poetry' } | Select-Object FullName
```

### 執行結果（Exit code: `0`）

```text
=== OTHER LOCATIONS ===
C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe
=== USER ROAMING PYTHON ===
Not found: C:\Users\KSUEDU\AppData\Roaming\Python
=== TOP LEVEL C:\ AND D:\ ===
=== PROGRAMDATA CONDA/PYTHON ===
=== LOCALAPPDATA PROGRAMS ===

FullName                                     
--------                                     
C:\Users\KSUEDU\AppData\Local\Programs\Common
C:\Users\KSUEDU\AppData\Local\Programs\Python
=== SITE-PACKAGES CHECK ===
                                             
                                             
                                             
                                             
                                             
                                             
                                             
                                             
=== CHECK CONDA ENVS / USERPROFILE DOTS ===
```

> 備註：`SITE-PACKAGES CHECK` 因與前一段 `Select-Object FullName` 的 PowerShell 表格格式輸出共用欄位定義，導致 `Name` 欄位顯示空白，因此於步驟 3 重新直接輸出名稱。

---

## 步驟 3：確認 `site-packages` 內容與 Windows 解除安裝登錄檔

### 執行指令

```powershell
Write-Output "=== SITE-PACKAGES ==="
(Get-ChildItem "C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Lib\site-packages").Name

Write-Output "=== PYTHON DIR ==="
(Get-ChildItem "C:\Users\KSUEDU\AppData\Local\Programs\Python").Name

Write-Output "=== UNINSTALL REGISTRY (PYTHON/CONDA) ==="
$regPaths = @(
    "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
    "HKLM:\Software\Wow6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*",
    "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
)
Get-ItemProperty $regPaths -ErrorAction SilentlyContinue |
    Where-Object { $_.DisplayName -match 'Python|Anaconda|Miniconda|Mamba|PyCharm|Spyder|Jupyter|Thonny' } |
    Select-Object DisplayName, DisplayVersion, InstallLocation | Format-Table -AutoSize
```

### 執行結果（Exit code: `0`）

```text
=== SITE-PACKAGES ===
pip
pip-22.2.1.dist-info
pkg_resources
setuptools
setuptools-63.2.0.dist-info
_distutils_hack
distutils-precedence.pth
README.txt
=== PYTHON DIR ===
Python310
=== UNINSTALL REGISTRY (PYTHON/CONDA) ===

DisplayName                                  DisplayVersion InstallLocation
-----------                                  -------------- ---------------
Python 3.10.6 Development Libraries (64-bit) 3.10.6150.0                   
Python 3.10.6 Test Suite (64-bit)            3.10.6150.0                   
Python 3.10.6 Utility Scripts (64-bit)       3.10.6150.0                   
Python 3.10.6 pip Bootstrap (64-bit)         3.10.6150.0                   
Python 3.10.6 Documentation (64-bit)         3.10.6150.0                   
Python 3.10.6 Add to Path (64-bit)           3.10.6150.0                   
Python 3.10.6 Executables (64-bit)           3.10.6150.0                   
Python 3.10.6 Tcl/Tk Support (64-bit)        3.10.6150.0                   
Python 3.10.6 Standard Library (64-bit)      3.10.6150.0                   
Python 3.10.6 Core Interpreter (64-bit)      3.10.6150.0                   
Python Launcher                              3.10.7882.0                   
Python 3.10.6 (64-bit)                       3.10.6150.0                   
```

---

## 步驟 4：整理並輸出報告檔案

* **動作**：透過檔案寫入工具（`write_file`）建立 [MyPythonPackages.md](file:///D:/A130E105_AGY/MyPythonPackages.md)（`Overwrite: true`）
* **結果**：`Created file.`
