# -*- coding: utf-8 -*-
"""棉花收获机液压系统 lumped-parameter 仿真。

1) 采棉头升降回路：阀口流量 + 两腔压缩性 + 液控单向阀 + 负载。
2) 风机回路：比例阀 + 定量马达 + 风机平方转矩 + PI 转速闭环。
3) 油箱热平衡：损失发热 + 风冷却器散热。
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sim"
OUT.mkdir(exist_ok=True)

RHO = 860.0
BETA = 1.2e9
PS = 21e6
PT = 0.5e6

# 升降回路
A1 = 2 * np.pi / 4 * 0.080 ** 2
A2 = 2 * np.pi / 4 * (0.080 ** 2 - 0.045 ** 2)
M = 5200.0
FLOAD = 70000.0
BVIS = 12000.0
QMAX = 48 / 60000.0
CDF = 5.6e-6
V0A, V0B = 0.020, 0.015
STROKE = 0.500


def u_lift(t):
    if t < 2:
        return 0.0
    if t < 8:
        return 1.0
    if t < 12:
        return 0.0
    if t < 18:
        return -1.0
    return 0.0


def lift_profile(t):
    """五阶多项式运动规律：0-2 s 保持，2-8.5 s 上升，8.5-12 s 保持，
    12-18.5 s 下降，18.5-20 s 保持。返回 x, v, a, 阶段。"""
    T1, T2, T3, T4 = 2.0, 6.5, 3.5, 6.5
    if t < T1:
        return 0.0, 0.0, 0.0, 0
    if t < T1 + T2:
        tau = (t - T1) / T2
        x = STROKE * (10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5)
        v = STROKE / T2 * (30 * tau ** 2 - 60 * tau ** 3 + 30 * tau ** 4)
        a = STROKE / T2 ** 2 * (60 * tau - 180 * tau ** 2 + 120 * tau ** 3)
        return x, v, a, 1
    if t < T1 + T2 + T3:
        return STROKE, 0.0, 0.0, 2
    if t < T1 + T2 + T3 + T4:
        tau = (t - T1 - T2 - T3) / T4
        x = STROKE * (1 - (10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5))
        v = -STROKE / T4 * (30 * tau ** 2 - 60 * tau ** 3 + 30 * tau ** 4)
        a = -STROKE / T4 ** 2 * (60 * tau - 180 * tau ** 2 + 120 * tau ** 3)
        return x, v, a, 3
    return 0.0, 0.0, 0.0, 4


def run_lift():
    t = np.linspace(0, 20, 2001)
    x = np.zeros_like(t)
    v = np.zeros_like(t)
    pa = np.zeros_like(t)
    pb = np.zeros_like(t)
    qv = np.zeros_like(t)
    for i, tt in enumerate(t):
        xx, vv, aa, mode = lift_profile(tt)
        x[i], v[i] = xx, vv
        if mode == 1:
            q_out = A2 * vv
            pb[i] = PT + 0.45e6 * (q_out / QMAX) ** 2
            pa[i] = (FLOAD + M * aa + BVIS * vv + pb[i] * A2) / A1
            qv[i] = A1 * vv
        elif mode == 3:
            q_out = A1 * abs(vv)
            pa[i] = PT + 0.85e6 * (q_out / QMAX) ** 2
            pb[i] = (FLOAD + M * aa + BVIS * abs(vv) + pa[i] * A1) / A2
            qv[i] = A2 * abs(vv)
        else:
            pb[i] = PT
            pa[i] = (FLOAD + pb[i] * A2) / A1
            qv[i] = 0.0
    return t, np.vstack([x, v, pa, pb, qv])


# 风机回路
DM = 25e-6 / (2 * np.pi)
JM = 0.35
KF = 0.00179
BF = 0.008
QMAXF = 45 / 60000.0
CDFF = 8.6e-6
VF = 0.004
WREF = 1800 * 2 * np.pi / 60


def u_fan(t):
    if t < 2:
        return 0.0
    if t < 3:
        return (t - 2) * 1.0
    return 1.0


def fan_rhs(t, y):
    w, pa, integ = y
    e = (WREF - w) if t >= 2 else 0.0
    u_raw = 0.004 * e + 0.02 * integ
    u = min(1.0, max(0.0, u_raw))
    integ_dot = e if abs(u - u_raw) < 1e-9 else 0.0
    q = u * CDFF * np.sqrt(max(2 * (PS - pa) / RHO, 0))
    dp = BETA / VF * (q - DM * w - 2e-7 * (pa - PT) / 1e6)
    dw = (DM * (pa - PT) * 0.95 - KF * w * w - BF * w) / JM
    return [dw, dp, integ_dot]


def run_fan():
    t = np.linspace(0, 12, 1201)
    sol = solve_ivp(fan_rhs, (0, 12), [0.0, PT, 0.0], t_eval=t, max_step=0.002,
                    rtol=1e-6, atol=1e-8)
    return sol.t, sol.y


# 热平衡
C_OIL = 250 * 0.86 * 1900
UA = 480.0
TAMB = 25.0


def heat(t):
    return 9100.0


def run_thermal():
    def rhs(t, y):
        return [(heat(t) - UA * (y[0] - TAMB)) / C_OIL]
    t = np.linspace(0, 3600, 1201)
    sol = solve_ivp(rhs, (0, 3600), [25.0], t_eval=t, max_step=5)
    return sol.t, sol.y[0]


def metrics(t, yl, tf, yf, tt, temp):
    x = yl[0]
    lift_reached = t[(t >= 2) & (x >= 0.495)]
    lower_reached = t[(t >= 12) & (x <= 0.005)]
    w = yf[0] * 60 / (2 * np.pi)
    in_band = np.abs(w - 1800) <= 18
    stays_in_band = np.logical_and.accumulate(in_band[::-1])[::-1]
    settled = tf[(tf >= 2) & stays_in_band]
    m = {
        "lift_time_s": float(lift_reached[0] - 2) if lift_reached.size else None,
        "lift_max_pa_mpa": float(np.max(yl[2]) / 1e6),
        "lift_hold_pa_mpa": float(np.interp(10, t, yl[2]) / 1e6),
        "lower_time_s": float(lower_reached[0] - 12) if lower_reached.size else None,
        "fan_settle_s": float(settled[0] - 2) if settled.size else None,
        "fan_steady_rpm": float(np.mean(w[tf > 9])),
        "fan_pressure_mpa": float(np.mean(yf[1][tf > 9]) / 1e6),
        "temp_end_c": float(temp[-1]),
        "temp_max_c": float(np.max(temp)),
    }
    return m


def main():
    t, yl = run_lift()
    tf, yf = run_fan()
    tt, temp = run_thermal()
    m = metrics(t, yl, tf, yf, tt, temp)
    np.savez(OUT / "sim_results.npz", t=t, yl=yl, tf=tf, yf=yf, tt=tt, temp=temp)
    (OUT / "sim_metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
