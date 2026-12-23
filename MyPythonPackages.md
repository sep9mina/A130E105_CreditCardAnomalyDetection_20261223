# 本機 Python 環境與套件清單

> 記錄時間：2026-12-23  
> 檢查範圍：系統 `PATH`、`py` 啟動器、常見安裝路徑、Windows 解除安裝登錄檔與目前工作區 `D:\A130E105_AGY`

## 環境總覽

| 項目 | 內容 |
| :--- | :--- |
| Python 版本 | `3.10.6` (64-bit, AMD64, MSC v.1932) |
| 完整版本字串 | `3.10.6 (tags/v3.10.6:9c7b4bd, Aug  1 2022, 21:53:49) [MSC v.1932 64 bit (AMD64)]` |
| 安裝根目錄 (`sys.prefix`) | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310` |
| 其他環境 | 未發現其他 Python 版本、Anaconda / Miniconda 或工作區虛擬環境（`.venv`） |

## 執行檔位置

| 類型 | 路徑 | 說明 |
| :--- | :--- | :--- |
| Python 主執行檔 | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\python.exe` | 主要直譯器 |
| Python 無視窗執行檔 | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\pythonw.exe` | 無主控台視窗版（GUI 程式用） |
| Python 啟動器 | `C:\Windows\py.exe` | Windows Python Launcher (`3.10.7882.0`) |
| `pip.exe` | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip.exe` | 套件管理工具 |
| `pip3.exe` | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.exe` | 套件管理工具 |
| `pip3.10.exe` | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts\pip3.10.exe` | 套件管理工具 |
| Windows 別名佔位檔 | `C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\python.exe` | Microsoft Store 系統別名（非實際安裝） |
| Windows 別名佔位檔 | `C:\Users\KSUEDU\AppData\Local\Microsoft\WindowsApps\python3.exe` | Microsoft Store 系統別名（非實際安裝） |

## 目錄位置

| 用途 | 路徑 | 狀態 |
| :--- | :--- | :--- |
| 安裝根目錄 (`sys.prefix` / `sys.base_prefix`) | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310` | 已存在 |
| 套件目錄 (`site-packages`) | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Lib\site-packages` | 已存在 |
| 指令腳本目錄 (`Scripts`) | `C:\Users\KSUEDU\AppData\Local\Programs\Python\Python310\Scripts` | 已存在 |
| 使用者套件目錄 (`USER_SITE`) | `C:\Users\KSUEDU\AppData\Roaming\Python\Python310\site-packages` | 尚未建立 |
| 使用者腳本目錄 (`USER_BASE\Scripts`) | `C:\Users\KSUEDU\AppData\Roaming\Python\Python310\Scripts` | 尚未建立 |

## 已安裝套件（`pip list`）

目前僅有初始內建的 2 個套件，尚未安裝其他第三方套件：

| 套件名稱 | 版本 |
| :--- | :--- |
| `pip` | `22.2.1` |
| `setuptools` | `63.2.0` |

> 提示：`pip` 檢查到可更新版本：`22.2.1` → `26.3.1`  
> 更新指令：`python.exe -m pip install --upgrade pip`

### `site-packages` 目錄實際項目

- `pip`
- `pip-22.2.1.dist-info`
- `pkg_resources`
- `setuptools`
- `setuptools-63.2.0.dist-info`
- `_distutils_hack`
- `distutils-precedence.pth`
- `README.txt`

## 常見已檢查但未安裝的項目

- Anaconda / Miniconda / Mambaforge / Miniforge
- `conda`、`uv`、`poetry`
- 其他版本的 Python（如 3.11 / 3.12 / 3.13）
- 工作區 `D:\A130E105_AGY` 內的虛擬環境（目前僅有 `creditcard.csv`）
