# Windows 运行支持改动说明

本文记录本次为让项目在 Windows / PowerShell 环境中可直接初始化和运行所做的改动。

## 改动概览

1. 新增 Windows 初始化脚本 `init.ps1`
   - 自动查找 Python 3.10+。
   - 创建项目虚拟环境 `.venv`。
   - 安装 `requirements.txt` 依赖。
   - 读取 `.env` 中的 `TUSHARE_TOKEN`。
   - 创建 `output` 目录。
   - 运行测试验证环境。

2. 更新 `README.md`
   - 增加 Windows PowerShell 首次安装命令。
   - 增加 Windows PowerShell 更新依赖命令。
   - 增加 Windows 下配置 `.env` 和 `TUSHARE_TOKEN` 的说明。
   - 保留原有 macOS / Linux / Git Bash 的 `init.sh` 使用方式。

3. 修复 Windows 编码问题
   - Windows 中文环境默认编码常为 GBK，读取 UTF-8 JSON / HTML / fixture 时可能报 `UnicodeDecodeError`。
   - 已将相关测试与缓存文件读写显式指定为 `encoding="utf-8"`。

4. 修复 Windows 临时文件删除问题
   - Windows 不允许删除仍被打开的文件。
   - `scripts/download_report.py` 中 PDF magic bytes 校验失败时，改为先退出文件写入上下文，再删除 `.tmp` 临时文件，避免 `WinError 32`。

5. 修复缓存立即过期判断
   - `ScreenerCache.get(..., ttl_seconds=0)` 现在明确视为立即过期，返回 `None`。
   - 避免 Windows / 快速执行场景下时间差过小导致测试不稳定。

6. 优化 Token 缺失提示
   - `scripts/config.py` 中增加 Windows PowerShell 设置环境变量的提示：
     `$env:TUSHARE_TOKEN='your_token_here'`

## Windows 使用方式

在 PowerShell 中进入项目目录：

```powershell
cd E:\project\Turtle_investment_framework
```

如果遇到脚本执行策略限制，先在当前会话允许本地脚本：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

初始化环境：

```powershell
.\init.ps1
```

强制重新安装依赖：

```powershell
.\init.ps1 -ForceInstall
```

配置 Tushare Token：

```powershell
Copy-Item .env.sample .env
```

然后编辑 `.env`：

```text
TUSHARE_TOKEN=your_token_here
```

也可以只在当前 PowerShell 会话中设置：

```powershell
$env:TUSHARE_TOKEN='your_token_here'
```

## 运行示例

```powershell
.\.venv\Scripts\python.exe scripts\tushare_collector.py --code 600887.SH --output output\data_pack_market.md
```

## 验证结果

已在 Windows PowerShell 环境中执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\init.ps1
```

验证结果：

```text
789 passed, 3 skipped
```

其中 3 个 skipped 是因为当前环境未配置 `TUSHARE_TOKEN`，属于需要真实 Tushare API 的测试被跳过，不是 Windows 兼容性失败。

## 涉及文件

- `init.ps1`
- `README.md`
- `scripts/config.py`
- `scripts/download_report.py`
- `scripts/screener_core.py`
- `tests/test_derived_metrics.py`
- `tests/test_integration.py`
- `tests/test_output_format.py`
- `tests/test_pdf_preprocessor.py`
- `tests/test_screener.py`
- `tests/test_tushare_client.py`
