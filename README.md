# 自动关机小程序

一个简单的 Python 自动关机工具，支持图形界面和命令行两种用法。可在 Windows、macOS、Linux/Unix 上调用系统自带的 `shutdown` 命令设置关机倒计时。

## 功能

- 设置 N 分钟后自动关机。
- 取消已经设置的计划关机。
- 支持命令行预览模式，便于先检查将执行的系统命令。
- 不依赖第三方 Python 包；图形界面使用 Python 标准库 `tkinter`。

## 使用方法

### 图形界面

```bash
python auto_shutdown.py
```

在窗口里输入分钟数，点击“开始关机倒计时”。如果要取消，点击“取消计划关机”。

### 命令行

设置 30 分钟后关机：

```bash
python auto_shutdown.py 30
```

取消计划关机：

```bash
python auto_shutdown.py --cancel
```

只预览命令，不真正关机：

```bash
python auto_shutdown.py 30 --dry-run
```

Windows 下强制关闭应用后关机：

```bash
python auto_shutdown.py 30 --force
```

## 注意事项

- macOS 和部分 Linux/Unix 系统执行关机命令时可能需要管理员权限。
- Windows 的取消命令只能取消尚未开始执行的计划关机。
- 运行真实关机命令前，建议先使用 `--dry-run` 确认命令。
