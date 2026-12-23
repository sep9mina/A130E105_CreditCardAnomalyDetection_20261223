# 4 個 CLI 工具安裝與驗證過程記錄

> 記錄時間：2026-12-23  
> 執行環境：Windows PowerShell 5.1  
> 目標工具：GitHub CLI (`gh`)、Cloudflare Tunnel (`cloudflared`)、Google Colab CLI (`colab`)、Pi CLI (`pi`)

---

## 安裝結果總覽

| 工具 | 指令 | 目前版本 | 安裝方式 | 日後更新指令 |
| :--- | :--- | :--- | :--- | :--- |
| GitHub CLI | `gh` | `2.108.0` | `winget` (`--source winget`) | `winget upgrade --id GitHub.cli -e --source winget` |
| Cloudflare Tunnel | `cloudflared` | `2026.12.2` | `winget` (`--source winget`) | `winget upgrade --id Cloudflare.cloudflared -e --source winget` |
| Google Colab CLI | `colab` | `0.8.1` | `uv`（獨立 Python 3.12 環境） | `uv tool install --python 3.12 --upgrade google-colab-cli` |
| Pi CLI | `pi` | `1.11.0` | 官方安裝腳本 (`pi.dev/install.ps1`) | `pi update` |

> **環境補充**：本次安裝過程中一併補齊了 `uv` 工具以及獨立的 Node.js `v22.24.0`（位於 `C:\Users\KSUEDU\AppData\Local\pi-node\current`），未影響本機原有的 Python 3.10.6 環境。

---

## 步驟 1：安裝並檢查更新 GitHub CLI (`gh`) 與 Cloudflare Tunnel (`cloudflared`)

### 1.1 遭遇問題：預設 `winget` 搜尋 `msstore` 失敗

執行預設 `winget` 安裝指令時，因連線 Microsoft Store 發生憑證驗證錯誤（`0x8a15005e`），但 `winget` 來源本身可正常找到套件：

```powershell
winget install --id GitHub.cli -e --accept-source-agreements --accept-package-agreements
winget install --id Cloudflare.cloudflared -e --accept-source-agreements --accept-package-agreements
```

部分錯誤訊息：
```text
搜尋來源時失敗: msstore
執行命令時，發生意外的錯誤：
0x8a15005e : The server certificate did not match any of the expected values.

在工作來源中找到下列套件。
請使用 '--source' 選項指定其中一個以繼續。
名稱       識別碼     來源
----------------------------
GitHub CLI GitHub.cli winget
```

### 1.2 解決方式：指定 `--source winget`

加上 `--source winget` 跳過 `msstore` 後完成安裝與更新檢查：

```powershell
# 1. GitHub CLI
winget install --id GitHub.cli -e --source winget --accept-source-agreements --accept-package-agreements
winget upgrade --id GitHub.cli -e --source winget --accept-source-agreements --accept-package-agreements

# 2. Cloudflare Tunnel CLI (cloudflared)
winget install --id Cloudflare.cloudflared -e --source winget --accept-source-agreements --accept-package-agreements
winget upgrade --id Cloudflare.cloudflared -e --source winget --accept-source-agreements --accept-package-agreements
```

### 1.3 版本驗證結果

```powershell
PS C:\Users\KSUEDU> gh --version
gh version 2.108.0 (2026-12-16)
https://github.com/cli/cli/releases/tag/v2.108.0

PS C:\Users\KSUEDU> cloudflared --version
cloudflared version 2026.12.2 (built 2026-12-17T05:15 UTC)
```

---

## 步驟 2：升級 `pip` 並安裝 Google Colab CLI (`colab`)

### 2.1 升級 `pip`（成功）

```powershell
PS C:\Users\KSUEDU> py -m pip install --upgrade pip
Requirement already satisfied: pip in c:\users\ksuedu\appdata\local\programs\python\python310\lib\site-packages (22.2.1)
Collecting pip
  Downloading pip-26.3.1-py3-none-any.whl (2.0 MB)
Successfully installed pip-26.3.1
```

### 2.2 遭遇問題：`google-colab-cli` 需要 Python 3.12+

本機原有環境為 Python 3.10.6，無法直接透過 `py -m pip` 安裝：

```text
PS C:\Users\KSUEDU> py -m pip install --upgrade google-colab-cli
ERROR: Ignored the following versions that require a different python version: ... 0.8.1 Requires-Python >=3.12 ...
ERROR: Could not find a version that satisfies the requirement google-colab-cli (from versions: none)
ERROR: No matching distribution found for google-colab-cli
```

### 2.3 解決方式：透過 `winget` 安裝 `uv`，再指定 Python 3.12 安裝

先前嘗試直接執行 `irm https://astral.sh/uv/install.ps1 | iex` 時視窗會自動關閉，因此改用 `winget` 安裝 `uv`：

```powershell
# 1. 安裝 uv
winget install --id astral-sh.uv -e --source winget --accept-source-agreements --accept-package-agreements

# 2. 重開 PowerShell 後指定 Python 3.12 安裝 google-colab-cli
uv tool install --python 3.12 --upgrade google-colab-cli
```

安裝完成輸出：
```text
Installed 1 executable: colab
warning: `C:\Users\KSUEDU\.local\bin` is not on your PATH
```

### 2.4 更新環境變數（`PATH`）

```powershell
PS C:\Users\KSUEDU> uv tool update-shell
Executable directory C:\Users\KSUEDU\.local\bin is already in PATH
```

---

## 步驟 3：安裝 Pi CLI (`pi`)

### 3.1 執行安裝指令（加上 `-NoExit` 避免視窗關閉）

```powershell
if (Get-Command pi -ErrorAction SilentlyContinue) {
    Write-Host "Pi 已安裝，目前版本：" -ForegroundColor Green
    pi --version
} else {
    Write-Host "尚未安裝 Pi，開始安裝..." -ForegroundColor Yellow
    powershell -NoExit -Command "irm https://pi.dev/install.ps1 | iex"
}
```

### 3.2 安裝過程重要輸出

```text
Pi needs Node.js 22.19.0 or newer and npm. Install standalone Node.js now? [Y/n]: Y
Downloading Node.js node-v22.24.0-win-x64 (100.0%)
Node.js installed at C:\Users\KSUEDU\AppData\Local\pi-node\current

Pi will install to C:\Users\KSUEDU\.pi\agent\bin\pi.cmd
  ok install complete
  ok configured Pi for PowerShell's Restricted execution policy

Pi was installed successfully.
Update Pi later with: pi update

Add C:\Users\KSUEDU\.pi\agent\bin to your user PATH now? [Y/n]: Y
Added C:\Users\KSUEDU\.pi\agent\bin to your user PATH.
```

---

## 步驟 4：最終版本總驗證（重開 PowerShell 視窗後）

```powershell
PS C:\Users\KSUEDU> gh --version
gh version 2.108.0 (2026-12-16)
https://github.com/cli/cli/releases/tag/v2.108.0

PS C:\Users\KSUEDU> cloudflared --version
cloudflared version 2026.12.2 (built 2026-12-17T05:15 UTC)

PS C:\Users\KSUEDU> colab version
Version: 0.8.1

PS C:\Users\KSUEDU> pi --version
1.11.0
```