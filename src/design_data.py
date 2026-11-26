# -*- coding: utf-8 -*-
"""4MZ-3 型棉花收获机液压系统设计参数（全项目统一数据源）。

所有尺寸单位：mm；压力：MPa；流量：L/min；质量：kg；功率：kW。
"""
from __future__ import annotations

import math

# ----------------------------------------------------------------------------
# 1. 整机与工况
# ----------------------------------------------------------------------------
MACHINE = {
    "model": "4MZ-3",
    "name": "4MZ-3 型自走式棉花收获机",
    "rows": 3,
    "row_spacing_mm": 760,
    "engine_power_kw": 118,
    "engine_speed_rpm": 2200,
    "mass_t": 6.8,
    "working_speed_kmh": 4.5,
    "productivity_ha_h": 1.0,
    "ambient_min_c": -10,
    "ambient_max_c": 45,
}

# ----------------------------------------------------------------------------
# 2. 液压系统总体参数
# ----------------------------------------------------------------------------
SYSTEM = {
    "pressure_mpa": 21.0,          # 工作压力
    "relief_mpa": 22.0,            # 主安全阀设定
    "peak_mpa": 25.0,              # 短时最高压力
    "return_pressure_mpa": 0.5,
    "ls_delta_mpa": 1.6,           # 负载敏感压差
    "pump_displacement_ml_r": 100.0,
    "pump_speed_rpm": 1480,
    "pump_flow_l_min": 148.0,
    "pump_model": "A10VSO100DFLR/31R-PPA12N00",
    "pump_pressure_bar": 250,
    "motor_power_kw": 75.0,
    "motor_model": "Y2-280S-4",
    "motor_speed_rpm": 1480,
    "tank_volume_l": 250.0,
    "fluid": "L-HM 46 抗磨液压油（ISO VG 46）",
    "cleanliness": "ISO 4406 18/16/13",
    "operating_temp_c": 55,
    "max_temp_c": 75,
    "filtration_um": 10,
    "cooler_capacity_kw": 12.0,
    "accumulator_l": 2.5,
    "accumulator_precharge_mpa": 2.5,
}

# ----------------------------------------------------------------------------
# 3. 执行元件与回路
# ----------------------------------------------------------------------------
# bore/rod/stroke: mm; load_kn: 单件负载; pressure: 设计压力 MPa;
# flow: 回路额定流量 L/min; qty: 数量
CIRCUITS = [
    dict(key="lift", name="采棉头升降", type="cylinder", qty=2,
         bore=80, rod=45, stroke=500, load_kn=35.0, pressure_mpa=16.0,
         flow_l_min=48.0, speed_m_s=0.080,
         valve="SV12-40R", hold="PC10-30×2", notes="双缸同步，液控单向阀锁紧"),
    dict(key="dump", name="集棉箱卸棉", type="cylinder", qty=2,
         bore=90, rod=50, stroke=700, load_kn=20.0, pressure_mpa=14.0,
         flow_l_min=38.0, speed_m_s=0.050,
         valve="SV12-40R", hold="PC10-30", notes="重力负载，节流下降"),
    dict(key="divider", name="分禾器折叠", type="cylinder", qty=2,
         bore=50, rod=28, stroke=250, load_kn=8.0, pressure_mpa=10.0,
         flow_l_min=14.0, speed_m_s=0.060,
         valve="SV10-31", hold="—", notes="3 通阀，差动/回程"),
    dict(key="fan", name="清杂风机驱动", type="motor", qty=1,
         displacement_ml_r=25.0, torque_nm=63.7, pressure_mpa=16.0,
         flow_l_min=45.0, speed_rpm=1800, power_kw=12.0,
         valve="SP12-20", hold="—", notes="比例调速，恒速闭环"),
    dict(key="conveyor", name="输送搅龙驱动", type="motor", qty=1,
         displacement_ml_r=20.0, torque_nm=44.6, pressure_mpa=14.0,
         flow_l_min=30.0, speed_rpm=1500, power_kw=7.0,
         valve="SV10-20+FR12-30F", hold="—", notes="定量马达，旁通调速"),
    dict(key="float", name="采棉头仿形浮动", type="cylinder", qty=2,
         bore=63, rod=35, stroke=200, load_kn=5.0, pressure_mpa=4.0,
         flow_l_min=12.0, speed_m_s=0.030,
         valve="PR10-32", hold="蓄能器 2.5 L", notes="减压+蓄能器恒压浮动"),
    dict(key="steer", name="转向", type="motor", qty=1,
         displacement_ml_r=12.0, torque_nm=0.0, pressure_mpa=10.0,
         flow_l_min=12.0, speed_rpm=1000, power_kw=2.0,
         valve="优先阀+转向器", hold="—", notes="独立齿轮泵供油，不进入主阀块"),
]

CIRCUIT_BY_KEY = {c["key"]: c for c in CIRCUITS}

# ----------------------------------------------------------------------------
# 4. HydraForce 插装阀选型表
# ----------------------------------------------------------------------------
# cavity: HydraForce 阀孔代号; qty; setting; function
VALVES = [
    dict(tag="V1", model="RV12-26", cavity="VC12-2", qty=1,
         function="系统主安全阀", rated_flow=151, rated_pressure=241,
         setting="22 MPa", coil="—", note="先导式，P→T"),
    dict(tag="V2", model="RV10-22", cavity="VC10-2", qty=1,
         function="LS 压差安全阀", rated_flow=30, rated_pressure=241,
         setting="23 MPa", coil="—", note="限制 LS 压差"),
    dict(tag="V3a", model="CV12-20", cavity="VC12-2", qty=1,
         function="主进油单向阀", rated_flow=100, rated_pressure=240,
         setting="—", coil="—", note="P→P1，通流 148 L/min"),
    dict(tag="V3b", model="CV10-20", cavity="VC10-2", qty=1,
         function="风机旁通单向阀", rated_flow=45, rated_pressure=240,
         setting="—", coil="—", note="风机比例阀旁通"),
    dict(tag="V4", model="SV12-40R", cavity="VC12-4", qty=2,
         function="采棉头升降 / 集棉箱卸棉换向", rated_flow=60, rated_pressure=240,
         setting="—", coil="24 VDC", note="2 位 4 通，60 L/min"),
    dict(tag="V5a", model="PC10-30", cavity="VC10-3", qty=2,
         function="采棉头升降液控单向阀", rated_flow=30, rated_pressure=240,
         setting="—", coil="—", note="液控比 4:1，双缸各 1 只"),
    dict(tag="V5c", model="PC10-32", cavity="VC10-3", qty=1,
         function="集棉箱卸棉液控单向阀", rated_flow=40, rated_pressure=240,
         setting="—", coil="—", note="40 L/min，负载保持"),
    dict(tag="V6", model="SV10-31", cavity="VC10-3", qty=1,
         function="分禾器折叠换向", rated_flow=22.7, rated_pressure=207,
         setting="—", coil="24 VDC", note="3 通 2 位"),
    dict(tag="V7", model="SP12-20", cavity="VC12-2", qty=1,
         function="风机比例调速", rated_flow=100, rated_pressure=250,
         setting="—", coil="24 VDC", note="比例座阀，PWM 控制"),
    dict(tag="V8", model="SV10-20", cavity="VC10-2", qty=1,
         function="输送搅龙启停", rated_flow=45, rated_pressure=207,
         setting="—", coil="24 VDC", note="2 通常闭"),
    dict(tag="V9", model="FR12-30F", cavity="VC12-3", qty=1,
         function="输送搅龙流量调节", rated_flow=49, rated_pressure=240,
         setting="30 L/min", coil="—", note="压力补偿，优先旁通"),
    dict(tag="V10", model="PR10-32", cavity="VC10-3", qty=1,
         function="仿形回路减压/溢流", rated_flow=30, rated_pressure=207,
         setting="4 MPa", coil="—", note="减压 4 MPa，过载溢流"),
    dict(tag="V11", model="LS10-30", cavity="VC10-3", qty=1,
         function="LS 负载信号梭阀", rated_flow=30, rated_pressure=240,
         setting="—", coil="—", note="高压优先"),
    dict(tag="V12", model="VC10-2 堵头", cavity="VC10-2", qty=1,
         function="备用阀孔堵头", rated_flow=0, rated_pressure=240,
         setting="—", coil="—", note="扩展预留"),
]
VALVE_BY_TAG = {v["tag"]: v for v in VALVES}

# ----------------------------------------------------------------------------
# 5. 阀块
# ----------------------------------------------------------------------------
MANIFOLD = {
    "length": 380.0,
    "width": 270.0,
    "height": 140.0,
    "material": "6061-T651 铝合金",
    "yield_mpa": 276.0,
    "allowable_mpa": 100.0,
    "test_pressure_mpa": 33.0,
    "weight_kg": 37.2,
    "port_p": "SAE 20 (1-5/8-12)",
    "port_t": "SAE 20 (1-5/8-12)",
    "port_work": "SAE 10 (7/8-14)",
    "port_pilot": "SAE 6 (9/16-18)",
    "cavity_grid_x": [50.0, 140.0, 230.0, 320.0],
    "cavity_grid_y": [35.0, 95.0, 160.0, 225.0],
}

# 阀孔布置：(x, y, 阀孔, 阀型号, 位号, 功能)
CAVITY_LAYOUT = [
    (50, 225, "VC12-2", "RV12-26", "V1", "主安全阀"),
    (140, 225, "VC10-2", "RV10-22", "V2", "LS 安全阀"),
    (230, 225, "VC12-2", "CV12-20", "V3a", "主进油单向阀"),
    (320, 225, "VC10-3", "LS10-30", "V11", "LS 梭阀"),
    (50, 160, "VC12-4", "SV12-40R", "V4a", "升降换向"),
    (140, 160, "VC10-3", "PC10-30", "V5a", "升降锁紧 A"),
    (230, 160, "VC10-3", "PC10-30", "V5b", "升降锁紧 B"),
    (320, 160, "VC10-3", "PR10-32", "V10", "仿形减压"),
    (50, 95, "VC12-4", "SV12-40R", "V4b", "卸棉换向"),
    (140, 95, "VC10-3", "PC10-32", "V5c", "卸棉锁紧"),
    (230, 95, "VC10-3", "SV10-31", "V6", "分禾器换向"),
    (320, 95, "VC10-2", "SV10-20", "V8", "搅龙启停"),
    (50, 35, "VC12-2", "SP12-20", "V7", "风机比例调速"),
    (140, 35, "VC12-3", "FR12-30F", "V9", "搅龙流量调节"),
    (230, 35, "VC10-2", "CV10-20", "V3b", "风机旁通单向阀"),
    (320, 35, "VC10-2", "堵头", "V12", "备用"),
]

# 阀孔深度（mm，从阀块上表面计）
CAVITY_DEPTH = {
    "VC12-2": 48.8,
    "VC12-3": 73.4,
    "VC12-4": 98.0,
    "VC10-2": 38.1,
    "VC10-3": 47.6,
}

# 油口：(代号, 位置, x/y 坐标, 螺纹, 功能)
PORTS = [
    ("P", "front", 55, "SAE 20", "主进油"),
    ("T", "front", 115, "SAE 20", "主回油"),
    ("A1", "front", 175, "SAE 10", "升降有杆腔"),
    ("B1", "front", 235, "SAE 10", "升降无杆腔"),
    ("LS", "front", 295, "SAE 6", "负载敏感"),
    ("A2", "back", 55, "SAE 10", "卸棉有杆腔"),
    ("B2", "back", 115, "SAE 10", "卸棉无杆腔"),
    ("A3", "back", 175, "SAE 8", "分禾器"),
    ("A4", "back", 235, "SAE 10", "风机"),
    ("A5", "back", 295, "SAE 10", "搅龙"),
    ("X", "back", 340, "SAE 6", "蓄能器"),
]

# ----------------------------------------------------------------------------
# 6. 泵站三维布置
# ----------------------------------------------------------------------------
PUMP_STATION = {
    "skid": (2800, 1100, 80),
    "tank": (950, 700, 600),
    "tank_wall": 5,
    "tank_oil_level": 376,
    "motor": (1100, 560, 900),
    "pump": (260, 240, 240),
    "manifold_pos": (950, 0, 950),
    "filter_pos": (1250, -380, 732),
    "cooler_pos": (1100, 300, 120),
    "accumulator_pos": (300, 430, 732),
}

# ----------------------------------------------------------------------------
# 7. BOM
# ----------------------------------------------------------------------------
BOM = [
    ("01", "机架", "2800×1100×80", "Q235B 方管", 1, "喷塑 RAL1023"),
    ("02", "油箱", "950×700×600", "Q235B δ5", 1, "内壁环氧涂层"),
    ("03", "油箱盖", "970×720×8", "Q235B δ8", 1, "—"),
    ("04", "吸油过滤器", "WU-160×100-J", "组件", 1, "100 目"),
    ("05", "空气滤清器", "QUQ2-10×1.0", "组件", 1, "带呼吸阀"),
    ("06", "液位计", "YWZ-150T", "组件", 1, "0～600 mm"),
    ("07", "电动机", "Y2-280S-4 75 kW", "组件", 1, "B3 安装"),
    ("08", "联轴器", "ML8 φ65/φ40", "组件", 1, "弹性柱销"),
    ("09", "钟形罩", "φ450/φ300×190", "Q235B", 1, "—"),
    ("10", "液压泵", "A10VSO100DFLR", "组件", 1, "100 mL/r"),
    ("11", "阀块", "380×270×140", "6061-T651", 1, "硬质阳极氧化"),
    ("12", "回油过滤器", "RF-240×10F-Y", "组件", 1, "10 μm β200"),
    ("13", "风冷却器", "AH-1412T 12 kW", "组件", 1, "带 0.55 kW 风机"),
    ("14", "蓄能器", "NXQ-2.5/10-L", "组件", 1, "皮囊式"),
    ("15", "高压软管", "DN25×1200", "组件", 1, "4SP，35 MPa"),
    ("16", "回油软管", "DN32×1000", "组件", 1, "4SH"),
    ("17", "吸油软管", "DN50×900", "组件", 1, "钢丝增强"),
    ("18", "LS 软管", "DN6×1400", "组件", 1, "2SN"),
    ("19", "插装阀组", "HydraForce 12 种", "组件", 14, "见阀块图"),
    ("20", "压力表", "YN-100 0～40 MPa", "组件", 1, "带阻尼"),
    ("21", "电机底座", "1250×720×120", "Q235B", 1, "—"),
    ("22", "泵底座", "520×420×305", "Q235B", 1, "—"),
]
