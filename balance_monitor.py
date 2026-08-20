# -*- coding: utf-8 -*-
"""DeepSeek API 余额实时监控托盘工具（Windows）。

- 常驻系统托盘，后台隐藏运行（无终端窗口）。
- 定时自动查询余额，余额变化时弹出系统通知。
- 左键/菜单点击弹出余额详情窗口。
- API key 从同目录 config.json 读取，绝不写入代码或日志。

依赖：pip install pystray pillow requests
启动：双击 start_balance_monitor.vbs（无黑框）或 pythonw balance_monitor.py
"""

import json
import os
import threading
import time
import tkinter as tk
from tkinter import messagebox

import requests
import pystray
from PIL import Image, ImageDraw

BASE_URL = "https://api.deepseek.com/user/balance"
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
DEFAULT_REFRESH_MINUTES = 30

# 全局状态（仅主进程内使用）
_state = {
    "running": True,
    "auto_refresh": True,
    "last_text": "",
    "last_error": "",
}


def load_config():
    """读取 config.json；缺失或字段不全时返回带默认值的配置。"""
    cfg = {"api_key": "", "refresh_minutes": DEFAULT_REFRESH_MINUTES}
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                stored = json.load(f)
            if isinstance(stored, dict):
                cfg.update(stored)
        except (OSError, json.JSONDecodeError):
            pass
    if not isinstance(cfg.get("refresh_minutes"), (int, float)) or cfg["refresh_minutes"] <= 0:
        cfg["refresh_minutes"] = DEFAULT_REFRESH_MINUTES
    return cfg


def fetch_balance(api_key):
    """查询余额，返回 (展示文本, 原始数据)。失败抛异常由调用方处理。"""
    resp = requests.get(
        BASE_URL,
        headers={"Authorization": "Bearer %s" % api_key},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("is_available", True):
        raise RuntimeError("账号当前不可用（is_available=false）")
    lines = []
    for info in data.get("balance_infos", []):
        currency = info.get("currency", "?")
        total = info.get("total_balance", "0")
        granted = info.get("granted_balance", "0")
        topped = info.get("topped_up_balance", "0")
        lines.append(
            "%s：总额 %s（赠送 %s + 充值 %s）" % (currency, total, granted, topped)
        )
    if not lines:
        raise RuntimeError("响应中没有 balance_infos")
    return "\n".join(lines), data


def do_query():
    """执行一次查询，返回展示文本或错误描述（绝不抛异常）。"""
    cfg = load_config()
    api_key = (cfg.get("api_key") or "").strip()
    if not api_key:
        return "未配置 API key：请编辑 config.json 后重试"
    try:
        text, _ = fetch_balance(api_key)
        _state["last_text"] = text
        _state["last_error"] = ""
        return text
    except requests.RequestException as exc:
        msg = "网络或服务异常：%s" % exc
    except Exception as exc:  # 其他任何异常都转为可读文本
        msg = "查询失败：%s" % exc
    _state["last_error"] = msg
    return msg


def make_icon_image():
    """绘制托盘图标：蓝底圆 + 黄色 ¥。"""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 2, 62, 62), fill=(37, 99, 235))
    # ¥：两条斜线 + 竖线 + 两横
    d.line((22, 16, 32, 30), fill=(255, 215, 0), width=4)
    d.line((42, 16, 32, 30), fill=(255, 215, 0), width=4)
    d.line((32, 30, 32, 48), fill=(255, 215, 0), width=4)
    d.line((20, 40, 44, 40), fill=(255, 215, 0), width=4)
    d.line((20, 47, 44, 47), fill=(255, 215, 0), width=4)
    return img


def show_balance_popup():
    """查询余额并弹出详情窗口（在调用线程内新建一次性 Tk 实例）。"""
    text = do_query()
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showinfo("DeepSeek 余额", text)
    root.destroy()


def auto_refresh_loop(icon):
    """后台常驻循环：按配置间隔自动查询，余额变化时系统通知。"""
    while _state["running"]:
        cfg = load_config()
        interval = float(cfg.get("refresh_minutes", DEFAULT_REFRESH_MINUTES)) * 60.0
        time.sleep(interval)
        if not _state["running"] or not _state["auto_refresh"]:
            continue
        text = do_query()
        prev = _state["last_text"]
        if text and prev and text != prev and _state["last_error"] == "":
            try:
                icon.notify("余额变化：\n%s" % text, "DeepSeek 余额监控")
            except Exception:
                pass  # 通知失败不影响主流程


def on_quit(icon, item):
    _state["running"] = False
    icon.stop()


def on_toggle_auto(icon, item):
    _state["auto_refresh"] = not _state["auto_refresh"]


def main():
    # 启动时先查询一次，作为后续“余额变化”比较的基线，不弹窗。
    do_query()

    menu = pystray.Menu(
        pystray.MenuItem("查看余额", lambda icon, item: show_balance_popup(), default=True),
        pystray.MenuItem(
            "自动刷新",
            on_toggle_auto,
            checked=lambda item: _state["auto_refresh"],
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("退出", on_quit),
    )
    icon = pystray.Icon(
        "deepseek-balance-monitor",
        make_icon_image(),
        "DeepSeek 余额监控",
        menu,
    )
    threading.Thread(target=auto_refresh_loop, args=(icon,), daemon=True).start()
    icon.run()


if __name__ == "__main__":
    main()
