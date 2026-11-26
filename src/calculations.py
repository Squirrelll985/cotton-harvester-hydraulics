# -*- coding: utf-8 -*-
"""液压系统设计计算，输出 JSON 与 Markdown 汇总。"""
from __future__ import annotations

import json
import math
from pathlib import Path

from design_data import CIRCUITS, SYSTEM, MANIFOLD, MACHINE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sim"


def area(bore: float, rod: float = 0.0) -> tuple[float, float]:
    ap = math.pi / 4 * bore ** 2
    ar = math.pi / 4 * (bore ** 2 - rod ** 2)
    return ap, ar


def calc() -> dict:
    res = {"machine": MACHINE, "system": SYSTEM, "circuits": []}

    for c in CIRCUITS:
        row = dict(c)
        if c["type"] == "cylinder":
            ap, ar = area(c["bore"], c["rod"])
            row["area_p_mm2"] = ap
            row["area_r_mm2"] = ar
            row["pressure_calc_mpa"] = c["load_kn"] * 1000 / ap
            row["flow_calc_l_min"] = c["qty"] * ap * c["speed_m_s"] * 1000 * 60 / 1e6
            row["flow_rod_l_min"] = c["qty"] * ar * c["speed_m_s"] * 1000 * 60 / 1e6
            row["power_kw"] = c["pressure_mpa"] * c["flow_l_min"] / 60
        else:
            d = c.get("displacement_ml_r", 0)
            n = c.get("speed_rpm", 0)
            row["flow_calc_l_min"] = d * n / 1000
            row["torque_calc_nm"] = d * c["pressure_mpa"] / (2 * math.pi)
            row["power_kw"] = c["pressure_mpa"] * row["flow_calc_l_min"] / 60
        res["circuits"].append(row)

    # 泵与功率
    q = SYSTEM["pump_displacement_ml_r"] * SYSTEM["pump_speed_rpm"] / 1000
    p_hyd = SYSTEM["pressure_mpa"] * q / 60
    eta = 0.88
    p_shaft = p_hyd / eta
    res["pump"] = {
        "flow_l_min": q,
        "hydraulic_power_kw": p_hyd,
        "shaft_power_kw": p_shaft,
        "motor_margin": SYSTEM["motor_power_kw"] / p_shaft,
        "tank_ratio": SYSTEM["tank_volume_l"] / q,
        "heat_loss_kw": p_hyd * (1 / eta - 1) + 2.0,
    }

    # 管路流速
    pipes = []
    for name, qq, v in [("pressure", q, 6.0), ("return", q, 3.0),
                        ("suction", q, 1.2), ("ls", 2.0, 2.0), ("drain", 3.0, 1.5)]:
        d = math.sqrt(4 * qq / 1000 / 60 / (math.pi * v)) * 1000
        pipes.append(dict(name=name, flow=qq, velocity=v, diameter_mm=d))
    res["pipes"] = pipes

    # 散热
    loss = res["pump"]["heat_loss_kw"]
    ua = 480.0  # W/K
    dt = loss * 1000 / ua
    res["thermal"] = {"loss_kw": loss, "ua_w_k": ua, "delta_t_k": dt,
                      "steady_temp_c": 25 + dt, "cooler_kw": SYSTEM["cooler_capacity_kw"]}

    # 阀块壁厚
    p = SYSTEM["peak_mpa"]
    d = 29.2
    sigma = MANIFOLD["allowable_mpa"]
    t = p * d / (2 * sigma - p)
    res["manifold"] = {"calc_wall_mm": t, "min_wall_mm": 10.0,
                       "bottom_wall_mm": MANIFOLD["height"] - 98.0,
                       "weight_kg": MANIFOLD["weight_kg"]}

    # 蓄能器
    float_c = next(c for c in res["circuits"] if c["key"] == "float")
    dv = 2 * float_c["area_p_mm2"] * 20 / 1e6  # L, ±20 mm
    res["accumulator"] = {"delta_v_l": dv, "volume_l": SYSTEM["accumulator_l"],
                          "ratio": SYSTEM["accumulator_l"] / max(dv, 1e-9)}

    # 油箱
    res["tank"] = {"volume_l": SYSTEM["tank_volume_l"],
                   "oil_mass_kg": SYSTEM["tank_volume_l"] * 0.86,
                   "heat_capacity_j_k": SYSTEM["tank_volume_l"] * 0.86 * 1900}
    return res


def markdown(res: dict) -> str:
    lines = ["# 设计计算结果", ""]
    lines.append(f"泵理论流量：{res['pump']['flow_l_min']:.1f} L/min；"
                 f"液压功率：{res['pump']['hydraulic_power_kw']:.1f} kW；"
                 f"轴功率：{res['pump']['shaft_power_kw']:.1f} kW；"
                 f"电机余量：{res['pump']['motor_margin']:.2f}")
    lines += ["", "| 回路 | 类型 | 计算压力/MPa | 计算流量/(L/min) | 功率/kW |",
              "|---|---|---:|---:|---:|"]
    for c in res["circuits"]:
        pr = c.get("pressure_calc_mpa", c.get("pressure_mpa"))
        lines.append(f"| {c['name']} | {c['type']} | {pr:.2f} | "
                     f"{c['flow_calc_l_min']:.1f} | {c['power_kw']:.1f} |")
    lines += ["", "| 管路 | 流量/(L/min) | 流速/(m/s) | 计算内径/mm |",
              "|---|---:|---:|---:|"]
    for p in res["pipes"]:
        lines.append(f"| {p['name']} | {p['flow']:.1f} | {p['velocity']:.1f} | {p['diameter_mm']:.1f} |")
    lines += ["", f"阀块计算壁厚：{res['manifold']['calc_wall_mm']:.1f} mm；"
                  f"取最小壁厚 {res['manifold']['min_wall_mm']:.0f} mm；"
                  f"底部壁厚 {res['manifold']['bottom_wall_mm']:.0f} mm。"]
    lines += ["", f"散热量：{res['thermal']['loss_kw']:.1f} kW；"
                  f"稳态油温：{res['thermal']['steady_temp_c']:.1f} ℃。"]
    lines += ["", f"蓄能器有效容积需求：{res['accumulator']['delta_v_l']*1000:.0f} mL；"
                  f"选 2.5 L，储备系数 {res['accumulator']['ratio']:.1f}。"]
    return "\n".join(lines)


if __name__ == "__main__":
    r = calc()
    OUT.mkdir(exist_ok=True)
    (OUT / "design_results.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    md = markdown(r)
    (OUT / "design_results.md").write_text(md, encoding="utf-8")
    print(md)
