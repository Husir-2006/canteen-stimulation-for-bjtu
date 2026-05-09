# BJTU 食堂就餐仿真系统（Canteen Simulation System）

> 北京交通大学《软件综合实训》课程作业
> 小组成员：24281098 胡哲祺、24281112 温豪杰、24281118 杨大松

基于 **M/M/c 多服务台排队论模型** 的桌面端食堂就餐仿真系统。结合北京交通大学学生活动中心一楼食堂的实际就餐场景，提供初始参数配置、仿真过程实时可视化、运行控制（暂停 / 继续 / 停止）以及仿真结束后的数据分析与图表展示等功能。

---

## 目录

- [一、功能特性](#一功能特性)
- [二、项目结构](#二项目结构)
- [三、环境要求](#三环境要求)
- [四、快速开始（克隆即用）](#四快速开始克隆即用)
- [五、配置说明](#五配置说明)
- [六、打包为可执行文件（可选）](#六打包为可执行文件可选)
- [七、常见问题排查](#七常见问题排查)
- [八、辅助脚本说明](#八辅助脚本说明)

---

## 一、功能特性

- **参数配置**：自定义食堂数量与窗口数、教学楼分布与学生人数、服务时间、午高峰人流强度、脉冲扩散等关键参数。
- **实时仿真**：可视化展示每个食堂的排队人数与等待时间随时间变化的曲线。
- **运行控制**：仿真过程中可暂停、继续、停止。
- **数据分析**：仿真结束后自动生成统计图表（CSV / 图片）与优化建议。
- **配置持久化**：所有参数保存至 `config.json`，下次启动自动加载。

---

## 二、项目结构

```
pythonProject/
├── main.py                  # 程序入口
├── config.json              # 仿真参数配置（运行时可在 GUI 中修改）
├── requirements.txt         # 运行依赖
├── canteen_sim.spec         # PyInstaller 打包配置
│
├── gui/                     # Tkinter 桌面端界面
│   ├── main_window.py       # 主窗口
│   ├── config_window.py     # 参数配置窗口
│   ├── simulation_window.py # 仿真运行窗口
│   ├── result_window.py     # 结果展示窗口
│   ├── widgets.py           # 自定义控件
│   └── _*_mixin.py          # 主窗口拆分出的功能 mixin
│
├── simulation_engine.py     # M/M/c 排队模型仿真引擎
├── config_module.py         # 配置加载与默认参数
├── analysis_module.py       # 数据分析与图表生成
├── matplotlib_rc.py         # matplotlib 中文显示配置
├── verify_sim.py            # 仿真结果命令行校验脚本
│
├── 过程记录文件/            # 项目过程文档（任务书、设计说明、测试报告等）
└── 参考代码/                # 参考资料
```

---

## 三、环境要求

| 项目         | 要求                                                       |
| ------------ | ---------------------------------------------------------- |
| 操作系统     | Windows 10 / 11（推荐）；macOS / Linux 亦可运行            |
| Python       | **3.9 ≤ Python < 3.13**（推荐 3.10 或 3.11）               |
| Tkinter      | Python 自带；Linux 需手动安装（见下方说明）                |
| 显示中文     | 系统需安装中文字体（Windows 自带「微软雅黑」即可）         |
| 磁盘空间     | 安装依赖约需 ~500 MB                                        |

> **Python 版本注意**：matplotlib 与 pandas 在 Python 3.13 上可能存在兼容性问题，建议使用 3.10 / 3.11。

---

## 四、快速开始（克隆即用）

### 1. 克隆仓库

```bash
git clone https://github.com/Husir-2006/canteen-stimulation-for-bjtu.git
cd canteen-stimulation-for-bjtu
```

### 2. 创建并激活虚拟环境（强烈推荐）

**Windows（PowerShell）：**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> 若 PowerShell 拒绝执行脚本，先以管理员身份运行：
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**Windows（CMD）：**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux：**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` 仅包含运行主程序所需的核心依赖：

```
pandas>=2.0,<3.0
numpy>=1.24,<3.0
matplotlib>=3.7,<4.0
```

### 4. Linux 用户额外安装 Tkinter（仅 Linux 需要）

```bash
# Debian / Ubuntu
sudo apt-get install python3-tk

# Fedora / RHEL
sudo dnf install python3-tkinter

# Arch
sudo pacman -S tk
```

### 5. 启动程序

```bash
python main.py
```

启动后将弹出主窗口，可在「参数配置」页签中调整仿真参数，点击「开始仿真」即可运行。

---

## 五、配置说明

所有参数集中保存在项目根目录下的 `config.json` 中，主要字段如下：

| 字段                                | 含义                                       |
| ----------------------------------- | ------------------------------------------ |
| `service_time`                      | 单个学生平均打饭服务时间（分钟）           |
| `sim_duration_minutes`              | 仿真总时长（分钟）                         |
| `background_rate_lunch_per_canteen` | 午高峰前每个食堂的背景到达率（人/分钟）    |
| `background_rate_after_per_canteen` | 高峰后每个食堂的背景到达率                 |
| `pre_peak_minutes`                  | 高峰前的过渡时长                           |
| `pulse_spread_minutes`              | 下课人流向食堂扩散的时间窗口               |
| `to_canteen_ratio`                  | 下课学生中前往食堂的比例                   |
| `tick_sleep`                        | 仿真步进间隔（秒），控制可视化播放速度     |
| `teaching_buildings`                | 教学楼列表（名称、学生数、下课时间）       |
| `canteens`                          | 食堂列表（名称、座位数、窗口数）           |
| `arrival_rate` / `peak_multiplier` / `burst_ratio` | 到达过程相关系数         |

**修改方式**：可直接编辑 JSON 文件，亦可在 GUI 的「参数配置」页签中可视化修改并保存。

---

## 六、打包为可执行文件（可选）

如需在没有 Python 环境的电脑上运行，可使用 PyInstaller 打包成单文件 `.exe`：

```bash
pip install pyinstaller
pyinstaller canteen_sim.spec
```

打包成功后，可执行文件位于 `dist/canteen_sim/` 目录下，双击即可运行。

> `canteen_sim.spec` 已预先配置 matplotlib 数据文件、隐藏导入及 `config.json` 资源，无需手动调整。

---

## 七、常见问题排查

### Q1: 启动报错 `ModuleNotFoundError: No module named 'tkinter'`

- **Windows / macOS**：重新安装 Python 时勾选 "tcl/tk and IDLE" 选项。
- **Linux**：执行第四步中的 `python3-tk` 安装命令。

### Q2: 图表中文显示为方框 / 乱码

程序已通过 `matplotlib_rc.py` 自动配置中文字体（优先「微软雅黑」、「SimHei」）。
若仍乱码，请确认系统已安装上述字体之一，或在 `matplotlib_rc.py` 中追加本机已安装的中文字体名称。

### Q3: `pip install` 安装 numpy / pandas 速度过慢

可使用国内镜像源加速：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q4: 在 Python 3.13 上安装失败

请改用 Python 3.10 或 3.11，可通过 [pyenv-win](https://github.com/pyenv-win/pyenv-win) 或官网安装包切换版本。

### Q5: GUI 字体过小 / 高分屏显示模糊（Windows）

程序在启动时会调用 `ctypes.windll.shcore.SetProcessDpiAwareness` 处理高 DPI；如仍不清晰，可在 `main.py` 启动前手动设置 Windows 显示缩放为 100%。

---

## 八、辅助脚本说明

以下脚本**非主程序运行所必需**，仅用于课程文档生成与结果验证：

| 脚本                           | 用途                                       | 额外依赖             |
| ------------------------------ | ------------------------------------------ | -------------------- |
| `verify_sim.py`                | 命令行运行一次仿真并打印关键指标           | 无                   |
| `generate_division_doc.py`     | 自动生成「小组开发任务划分说明」Word 文档  | `python-docx`        |
| `generate_huzheqi_docs.py`     | 生成个人开发阶段实训报告                   | `python-docx`        |
| `generate_integration_report.py` | 生成联调测试报告                         | `python-docx`        |
| `package_huzheqi.py`           | 打包个人提交材料（源代码 zip + 说明文档）  | `python-docx`        |

如需运行上述脚本，请额外安装：

```bash
pip install python-docx
```

---

## 许可证

本项目为 BJTU 软件综合实训课程作业，仅供学习交流使用。
