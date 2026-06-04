#!/usr/bin/env python3
"""A tiny cross-platform auto-shutdown timer with CLI and optional Tkinter GUI."""

from __future__ import annotations

import argparse
import platform
import shutil
import subprocess
import sys
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox


@dataclass(frozen=True)
class ShutdownCommand:
    """Represents a shutdown-related command and a human-readable note."""

    args: list[str]
    note: str


def get_system() -> str:
    """Return the current operating system name."""

    return platform.system().lower()


def build_shutdown_command(minutes: int, force: bool = False) -> ShutdownCommand:
    """Build the native shutdown command for the current platform."""

    if minutes < 0:
        raise ValueError("关机延迟分钟数不能小于 0。")

    system = get_system()
    if system == "windows":
        seconds = minutes * 60
        args = ["shutdown", "/s", "/t", str(seconds)]
        if force:
            args.append("/f")
        return ShutdownCommand(args=args, note=f"将在 {minutes} 分钟后关机。")

    if system == "darwin":
        # macOS shutdown requires administrator privileges for a delayed timer.
        when = "now" if minutes == 0 else f"+{minutes}"
        args = ["sudo", "shutdown", "-h", when]
        return ShutdownCommand(args=args, note="macOS 可能会要求输入管理员密码。")

    # Linux and most Unix-like systems.
    when = "now" if minutes == 0 else f"+{minutes}"
    args = ["shutdown", "-h", when]
    return ShutdownCommand(args=args, note="Linux/Unix 可能需要管理员权限。")


def build_cancel_command() -> ShutdownCommand:
    """Build the native command that cancels a pending shutdown."""

    system = get_system()
    if system == "windows":
        return ShutdownCommand(args=["shutdown", "/a"], note="已尝试取消计划关机。")

    if system == "darwin":
        return ShutdownCommand(
            args=["sudo", "killall", "shutdown"],
            note="已尝试取消 macOS 计划关机，可能需要管理员密码。",
        )

    return ShutdownCommand(args=["shutdown", "-c"], note="已尝试取消计划关机。")


def ensure_command_available(args: list[str]) -> None:
    """Validate that the target command exists before attempting execution."""

    if not args:
        raise ValueError("命令为空。")

    executable = args[0]
    if shutil.which(executable) is None:
        raise FileNotFoundError(f"找不到系统命令：{executable}")


def run_command(command: ShutdownCommand, dry_run: bool = False) -> str:
    """Run or preview a shutdown command and return a status message."""

    ensure_command_available(command.args)
    pretty = " ".join(command.args)
    if dry_run:
        return f"预览命令：{pretty}\n{command.note}"

    subprocess.run(command.args, check=True)
    return f"已执行：{pretty}\n{command.note}"


def parse_minutes(value: str) -> int:
    """Parse a positive integer minute value for argparse."""

    try:
        minutes = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("分钟数必须是整数。") from exc

    if minutes < 0:
        raise argparse.ArgumentTypeError("分钟数不能小于 0。")
    return minutes


def show_gui() -> None:
    """Open a small Tkinter GUI for scheduling or cancelling shutdown."""

    root = tk.Tk()
    root.title("自动关机小程序")
    root.resizable(False, False)

    frame = tk.Frame(root, padx=20, pady=18)
    frame.grid(row=0, column=0)

    tk.Label(frame, text="多少分钟后关机：").grid(row=0, column=0, sticky="w")
    minutes_var = tk.StringVar(value="30")
    entry = tk.Entry(frame, textvariable=minutes_var, width=12)
    entry.grid(row=0, column=1, padx=(8, 0), sticky="w")
    entry.focus_set()

    force_var = tk.BooleanVar(value=False)
    tk.Checkbutton(frame, text="强制关闭应用（Windows）", variable=force_var).grid(
        row=1, column=0, columnspan=2, sticky="w", pady=(10, 0)
    )

    status_var = tk.StringVar(value="请输入分钟数，然后点击开始。")
    tk.Label(frame, textvariable=status_var, fg="#333", wraplength=320, justify="left").grid(
        row=2, column=0, columnspan=2, sticky="w", pady=(12, 8)
    )

    def schedule_shutdown() -> None:
        try:
            minutes = parse_minutes(minutes_var.get().strip())
            command = build_shutdown_command(minutes, force=force_var.get())
            message = run_command(command)
        except Exception as exc:  # GUI boundary: show friendly errors instead of crashing.
            messagebox.showerror("操作失败", str(exc))
            status_var.set("操作失败，请检查权限或输入。")
            return

        messagebox.showinfo("已设置", message)
        status_var.set(message)

    def cancel_shutdown() -> None:
        try:
            command = build_cancel_command()
            message = run_command(command)
        except Exception as exc:  # GUI boundary: show friendly errors instead of crashing.
            messagebox.showerror("取消失败", str(exc))
            status_var.set("取消失败，请检查权限。")
            return

        messagebox.showinfo("已取消", message)
        status_var.set(message)

    button_row = tk.Frame(frame)
    button_row.grid(row=3, column=0, columnspan=2, sticky="e")
    tk.Button(button_row, text="开始关机倒计时", command=schedule_shutdown).grid(row=0, column=0, padx=(0, 8))
    tk.Button(button_row, text="取消计划关机", command=cancel_shutdown).grid(row=0, column=1)

    root.mainloop()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="自动关机小程序：支持图形界面和命令行。")
    parser.add_argument("minutes", nargs="?", type=parse_minutes, help="多少分钟后关机；不填则打开图形界面。")
    parser.add_argument("--cancel", action="store_true", help="取消已经设置的计划关机。")
    parser.add_argument("--force", action="store_true", help="Windows 下强制关闭正在运行的应用。")
    parser.add_argument("--dry-run", action="store_true", help="只打印将要执行的系统命令，不真正关机。")
    args = parser.parse_args(argv)

    try:
        if args.cancel:
            print(run_command(build_cancel_command(), dry_run=args.dry_run))
            return 0

        if args.minutes is None:
            show_gui()
            return 0

        print(run_command(build_shutdown_command(args.minutes, force=args.force), dry_run=args.dry_run))
        return 0
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
