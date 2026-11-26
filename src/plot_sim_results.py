# -*- coding: utf-8 -*-
"""生成说明书用仿真曲线图。"""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

d = np.load(ROOT / "sim" / "sim_results.npz")
t, yl, tf, yf, tt, temp = d["t"], d["yl"], d["tf"], d["yf"], d["tt"], d["temp"]
m = json.loads((ROOT / "sim" / "sim_metrics.json").read_text(encoding="utf-8"))

fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), dpi=300)
ax = axes[0]
ax.plot(t, yl[0] * 1000, color="#1f4e79", lw=1.6, label="位移")
ax.set_xlabel("时间 t/s")
ax.set_ylabel("位移 x/mm", color="#1f4e79")
ax.tick_params(axis="y", colors="#1f4e79")
ax.set_xlim(0, 20); ax.set_ylim(0, 550); ax.grid(ls=":", lw=0.5)
ax2 = ax.twinx()
ax2.plot(t, yl[2] / 1e6, color="#b22222", lw=1.1, ls="--", label="无杆腔压力")
ax2.plot(t, yl[3] / 1e6, color="#2e6b3a", lw=1.1, ls="-.", label="有杆腔压力")
ax2.set_ylabel("压力 p/MPa", color="#b22222"); ax2.tick_params(axis="y", colors="#b22222")
ax2.set_ylim(0, 25)
ax.set_title("(a) 采棉头升降回路")
lines = ax.get_lines() + ax2.get_lines()
ax.legend(lines, [l.get_label() for l in lines], fontsize=8, loc="upper right")

ax = axes[1]
w = yf[0] * 60 / (2 * np.pi)
ax.plot(tf, w, color="#1f4e79", lw=1.6, label="转速")
ax.axhline(1800, color="#888", lw=0.7, ls=":")
ax.set_xlabel("时间 t/s"); ax.set_ylabel("转速 n/(r/min)", color="#1f4e79")
ax.tick_params(axis="y", colors="#1f4e79")
ax.set_xlim(0, 12); ax.set_ylim(0, 2100); ax.grid(ls=":", lw=0.5)
ax2 = ax.twinx()
ax2.plot(tf, yf[1] / 1e6, color="#b22222", lw=1.1, ls="--", label="压力")
ax2.set_ylabel("压力 p/MPa", color="#b22222"); ax2.tick_params(axis="y", colors="#b22222")
ax2.set_ylim(0, 25)
ax.set_title("(b) 清杂风机转速闭环")
lines = ax.get_lines() + ax2.get_lines()
ax.legend(lines, [l.get_label() for l in lines], fontsize=8, loc="lower right")

ax = axes[2]
ax.plot(tt / 60, temp, color="#b22222", lw=1.8)
ax.axhline(75, color="#888", lw=0.7, ls=":")
ax.set_xlabel("时间 t/min"); ax.set_ylabel("油温 T/℃")
ax.set_xlim(0, 60); ax.set_ylim(20, 80); ax.grid(ls=":", lw=0.5)
ax.set_title("(c) 油箱热平衡")
ax.text(30, 45.2, f"稳态 {m['temp_end_c']:.1f} ℃", ha="center", fontsize=9, color="#b22222")

fig.tight_layout()
fig.savefig(ROOT / "sim" / "sim_plots.png", dpi=300)
print("saved")
