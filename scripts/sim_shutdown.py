"""模拟关机：给运行中的 AIMP Wallpaper 主窗口发 WM_QUERYENDSESSION + WM_ENDSESSION，核对壁纸是否恢复。"""
import ctypes
import json
import os
import re
import subprocess
import sys
import time
from ctypes import wintypes

sys.path.insert(0, r"E:/projects/aimp-wallpaper")
import comtypes
comtypes.CoInitialize()
from aimp_wallpaper import wallpaper

u = ctypes.windll.user32
log_path = os.path.join(os.environ["LOCALAPPDATA"], "aimp-wallpaper", "aimp-wallpaper.log")
cfg = json.load(open(os.path.join(os.environ["LOCALAPPDATA"], "aimp-wallpaper", "config.json"), encoding="utf-8"))
hwnd = int(re.findall(r"已接管关机消息 hwnd=(\d+)", open(log_path, encoding="utf-8").read())[-1])

dw = wallpaper._get_wallpaper_com()
mid = dw.GetMonitorDevicePathAt(0)
before = dw.GetWallpaper(mid)
orig = cfg["original_wallpaper"]

u.SendMessageTimeoutW(wintypes.HWND(hwnd), 0x11, 1, 0x80000000, 2, 3000, None)
r = ctypes.c_size_t()
t0 = time.time()
ok = u.SendMessageTimeoutW(wintypes.HWND(hwnd), 0x16, 1, 0x80000000, 2, 8000, ctypes.byref(r))
print(f"ENDSESSION ok={ok} ret={r.value} 耗时 {time.time() - t0:.2f}s")

# 系统应用新壁纸有零点几秒延迟，等一下再用新进程读
time.sleep(2.0)
after = subprocess.check_output(
    [sys.executable, "-c", "import sys,comtypes;comtypes.CoInitialize();sys.path.insert(0,r'E:/projects/aimp-wallpaper');"
     "from aimp_wallpaper import wallpaper;d=wallpaper._get_wallpaper_com();"
     "print(d.GetWallpaper(d.GetMonitorDevicePathAt(0)))"]).decode().strip()
print("before:", os.path.basename(before))
print("after :", os.path.basename(after))
print("orig  :", os.path.basename(orig))
print("RESTORED" if after == orig and before != after else "NOT-RESTORED")
