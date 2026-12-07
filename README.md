# 4MZ-3 型棉花收获机液压系统仿真

该案例的 Python 计算与仿真部分，包含执行机构计算、采棉头位移与压力、风机调速和油箱温升。升降采用给定运动曲线计算压力。

## 设计复核图册

原理图和曲线局部按同一归档的整图裁切，单位与图例沿用源图。

**液压泵站三维模型**

![液压泵站三维模型](docs/screenshots/inspection-01.webp)

**棉花收获机液压原理**

![棉花收获机液压原理](docs/screenshots/inspection-02.webp)

**支路与阀组局部**

![支路与阀组局部](docs/screenshots/inspection-03.webp)

**液压仿真曲线**

![液压仿真曲线](docs/screenshots/inspection-04.webp)

**位移与压力对照**

![位移与压力对照](docs/screenshots/inspection-05.webp)

**风机转速闭环**

![风机转速闭环](docs/screenshots/inspection-06.webp)

## 工程图与仿真

**液压泵站三维模型**

![液压泵站三维模型](docs/screenshots/cotton-hydraulics-pump.jpg)

**棉花收获机液压原理**

![棉花收获机液压原理](docs/screenshots/cotton-hydraulics-schematic.jpg)

**液压仿真曲线**

![液压仿真曲线](docs/screenshots/cotton-hydraulics-simulation.jpg)

## 运行

~~~powershell
python -m pip install -r requirements.txt
python src/calculations.py
python src/sim_model.py
python src/plot_sim_results.py
~~~

输出在 sim/。风机进入误差带并保持到仿真结束时才记录调节时间，未满足的指标记为 null。可以固定工况修改一项参数，比较 JSON 指标和曲线。工程图可在课设工坊案例页对照查看。
