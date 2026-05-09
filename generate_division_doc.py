"""一次性脚本：生成《03_小组开发任务划分说明》.docx"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# 全局中文字体设置
style = doc.styles["Normal"]
style.font.name = "宋体"
style.font.size = Pt(11)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# 页面边距
for section in doc.sections:
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)


def set_run_font(run, name="宋体", size=11, bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def add_heading(text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    if level == 0:
        set_run_font(run, "黑体", 18, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif level == 1:
        set_run_font(run, "黑体", 14, bold=True)
    elif level == 2:
        set_run_font(run, "黑体", 12, bold=True)
    return p


def add_para(text, indent_chars=0, size=11):
    p = doc.add_paragraph()
    if indent_chars:
        p.paragraph_format.first_line_indent = Pt(size * indent_chars)
    run = p.add_run(text)
    set_run_font(run, "宋体", size)
    p.paragraph_format.space_after = Pt(2)
    return p


# ============ 标题 ============
add_heading("《03_小组开发任务划分说明》", level=0)
doc.add_paragraph()

# ============ 一、小组基本信息 ============
add_heading("一、小组基本信息", level=1)
info = [
    ("分组编号：", "03"),
    ("项目名称：", "北京交通大学就餐仿真系统"),
    ("所处阶段：", "开发阶段"),
]
for k, v in info:
    p = doc.add_paragraph()
    r1 = p.add_run(k); set_run_font(r1, "宋体", 11, bold=True)
    r2 = p.add_run(v); set_run_font(r2, "宋体", 11)

add_para("小组成员：")
members = [
    ("组长", "胡哲祺", "24281098"),
    ("组员", "温豪杰", "24281112"),
    ("组员", "杨大松", "24281118"),
]
for role, name, sid in members:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    r = p.add_run(f"{role}    {name}    {sid}")
    set_run_font(r, "宋体", 11)

add_para(
    "划分方式：按系统三大功能模块划分，每位成员负责一个核心模块的全栈实现"
    "（业务逻辑 + 对应 GUI 界面 + 单元测试 + 个人源代码说明文档），"
    "组长额外承担集成、统筹与团队文档工作。"
)

# ============ 二、分工总原则 ============
add_heading("二、分工总原则", level=1)
principles = [
    "1. 一人一模块：依据《北京交通大学就餐仿真系统设计规格说明书》中划分的"
    "“初始配置模块、仿真引擎模块、数据分析与优化模块”三大模块，三位成员各负责一个模块。",
    "2. 模块 + 界面打包：每个模块由同一名成员同时负责对应的 Tkinter GUI 界面，"
    "避免业务逻辑与界面割裂。",
    "3. 松耦合接口：模块间通过约定数据接口协同——配置模块 → 仿真引擎使用 JSON / Python 字典；"
    "仿真引擎 → 数据分析使用 Pandas DataFrame，任一模块内部重构不影响他人。",
    "4. 自测自报：每位成员独立完成自己负责模块的单元测试，并提交个人源代码说明文档与单元测试报告。",
]
for t in principles:
    add_para(t)

# ============ 三、成员任务分配总览 ============
add_heading("三、成员任务分配总览", level=1)

table = doc.add_table(rows=1, cols=5)
table.style = "Light Grid Accent 1"
hdr = table.rows[0].cells
headers = ["成员", "负责模块", "对应 GUI 界面", "主要源代码文件", "工作量占比"]
for i, h in enumerate(headers):
    hdr[i].text = ""
    p = hdr[i].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    set_run_font(r, "黑体", 11, bold=True)

rows_data = [
    (
        "胡哲祺（组长）",
        "初始配置模块 + 项目统筹",
        "配置界面 + 主窗口框架",
        "config_module.py、gui/config_window.py、gui/main_window.py、main.py、config.json",
        "约 35%",
    ),
    (
        "温豪杰",
        "数据分析与优化模块",
        "结果展示界面",
        "analysis_module.py、gui/result_window.py、matplotlib_rc.py",
        "约 33%",
    ),
    (
        "杨大松",
        "仿真引擎模块",
        "模拟运行界面",
        "simulation_engine.py、gui/simulation_window.py",
        "约 32%",
    ),
]
for row_data in rows_data:
    row = table.add_row().cells
    for i, val in enumerate(row_data):
        row[i].text = ""
        p = row[i].paragraphs[0]
        r = p.add_run(val)
        set_run_font(r, "宋体", 10)

doc.add_paragraph()

# ============ 四、各成员具体任务分解 ============
add_heading("四、各成员具体任务分解", level=1)

# ---- 胡哲祺 ----
add_heading("（一）胡哲祺（24281098）—— 组长，初始配置模块负责人 + 项目统筹", level=2)

add_para("1. 初始配置模块（config_module.py）")
add_para("① 设计配置参数数据结构：学生到达率（float）、窗口数量（int）、服务时间（float）、食堂座位数（int）、各教学楼下课时间分布（list）。", indent_chars=2)
add_para("② 实现配置参数的 JSON 读写与持久化（config.json）。", indent_chars=2)
add_para("③ 参数有效性校验与默认值处理（如到达率 > 0、窗口数 1–10 等边界条件）。", indent_chars=2)

add_para("2. 配置界面（gui/config_window.py）")
add_para("① 长方形主窗口（约 800×600 像素），顶部标题“就餐仿真配置”。", indent_chars=2)
add_para("② 表单区：到达率输入框、窗口数下拉菜单、服务时间输入框、座位数输入框、下课时间分布编辑控件。", indent_chars=2)
add_para("③ “保存配置”“开始模拟”“退出”三个按钮，并实现参数 → 仿真引擎的传递。", indent_chars=2)

add_para("3. 主窗口与流程框架（gui/main_window.py、main.py）")
add_para("① 搭建程序入口与三界面跳转框架：配置 → 模拟运行 ↔ 结果展示 → 配置（循环）。", indent_chars=2)
add_para("② 全局异常处理与启动信息输出。", indent_chars=2)

add_para("4. UI 风格统一升级")
add_para("① 参考 Mobbin（mobbin.com）与 designerup.co 的设计趋势，定义新拟物主义（Neumorphism）+ Flat 双风格的全局色板（bg #E8ECF1 / accent #3B82F6 / shadow #C7CDD6）。", indent_chars=2)
add_para("② 重写 _make_card 为“深阴影 + 浅高光 + 白卡”三层嵌套结构，模拟柔光阴影下的浮起效果。", indent_chars=2)
add_para("③ 统一 ttk Accent / Soft / Danger 按钮风格、SegmentedControl 灰底白卡、Treeview 表格、matplotlib 图表配色。", indent_chars=2)

add_para("5. 项目统筹与集成")
add_para("① 牵头模块联调与集成测试，统一代码风格（PEP8）。", indent_chars=2)
add_para("② 维护 Git 仓库（master 分支合并、版本 tag），并把 GUI 拆成 mixin 文件降低多人协作冲突。", indent_chars=2)
add_para("③ 维护项目根目录 requirements.txt，锁定 pandas / numpy / matplotlib 等第三方依赖版本范围，方便他人一键 pip install -r requirements.txt 复现环境。", indent_chars=2)
add_para("④ 撰写《03_开发阶段小组沟通交流记录》《03_小组开发任务划分说明》两份团队文档，并按规范完成开发阶段的其他统筹工作。", indent_chars=2)

add_para("6. 个人交付物")
add_para("软件综合实训_24281098_胡哲祺_初始配置模块源代码.rar", indent_chars=2)
add_para("《软件综合实训_24281098_胡哲祺_单元测试报告》", indent_chars=2)
add_para("《软件综合实训_24281098_胡哲祺_开发阶段实训报告》", indent_chars=2)

# ---- 温豪杰 ----
add_heading("（二）温豪杰（24281112）—— 数据分析与优化模块负责人", level=2)

add_para("1. 数据分析与优化模块（analysis_module.py）")
add_para("① 实现 analyze(data) 接口：接收仿真引擎输出的 Pandas DataFrame。", indent_chars=2)
add_para("② 统计指标计算：平均等待时间、最大等待时间、窗口利用率、瓶颈窗口识别、空位利用率等。", indent_chars=2)
add_para("③ 优化建议生成逻辑：基于阈值规则给出“建议增加 N 个窗口”“建议错峰下课调整 X 分钟”等可执行建议。", indent_chars=2)

add_para("2. 结果展示界面（gui/_result_mixin.py、gui/result_window.py）")
add_para("① 左右布局：左侧表格显示统计数据，右侧嵌入 matplotlib 图表。", indent_chars=2)
add_para("② 图表实现：等待时间曲线、食堂负载热力图、各食堂峰值排队对比，并通过 matplotlib_rc.py 完成中文字体与样式配置。", indent_chars=2)
add_para("③ 底部按钮：“导出报告”（PDF 输出）、“优化建议”（弹出窗口显示）、“重新配置”（返回配置界面）。", indent_chars=2)
add_para("④ 新增「指标说明」卡片：把 12 条术语（基础到达 / 下课爆发 / 总队列 / 平均等待 / 最近等待 / 窗口利用率 / 座位饱和度 / 累计完成 / 累计到达 / 最拥挤食堂 / 散客 / 下课脉冲）以 chip 样式两列排列，每条带英文字段名与详细解释，方便对照 CSV。", indent_chars=2)

add_para("3. 单元测试")
add_para("① 使用 mock 数据构造典型仿真输出，验证统计计算正确性。", indent_chars=2)
add_para("② 验证图表在不同数据规模下的显示稳定性。", indent_chars=2)
add_para("③ 验证优化建议在边界条件下（极拥堵 / 空闲）的合理性。", indent_chars=2)

add_para("4. 个人交付物")
add_para("软件综合实训_24281112_温豪杰_数据分析与优化模块源代码.rar", indent_chars=2)
add_para("《软件综合实训_24281112_温豪杰_单元测试报告》", indent_chars=2)
add_para("《软件综合实训_24281112_温豪杰_开发阶段实训报告》", indent_chars=2)

# ---- 杨大松 ----
add_heading("(三）杨大松（24281118）—— 仿真引擎模块负责人", level=2)

add_para("1. 仿真引擎模块（simulation_engine.py）")
add_para("① 基于 M/M/c 排队论模型实现离散事件模拟主循环，每窗口每 tick 内 while 榨干空闲时间，支持 service_time < 1 分钟的高频服务。", indent_chars=2)
add_para("② 实现真实场景化的到达模型：散客分两档（下课前 60 分钟集中到达 + 下课后散客锐减）+ 下课脉冲按 pulse_spread_minutes 在多分钟内均匀扩散，模拟学生陆续从教学楼走到食堂的过程。", indent_chars=2)
add_para("③ 模拟学生到达 → 排队 → 就餐 → 离开的完整生命周期。", indent_chars=2)
add_para("④ 实现 simulate(params) 接口：输入配置字典，输出按时间步的排队长度、等待时间、窗口利用率、空位数、学生流动路径，统一以 Pandas DataFrame 返回。", indent_chars=2)
add_para("⑤ 模块内部按职责拆分为到达生成（ArrivalGenerator）与事件循环（SimEngine）两条逻辑线，提升可测试性与后续接入第三方仿真库（如 simpy）的扩展性。", indent_chars=2)

add_para("2. 模拟运行界面（gui/simulation_window.py）")
add_para("① 进度条 + 实时日志区（如“t=5min: 队列长度=10”）。", indent_chars=2)
add_para("② “暂停 / 继续”按钮，支持模拟过程的可控运行。", indent_chars=2)
add_para("③ 模拟结束后自动跳转到结果展示界面，并支持“返回配置”。", indent_chars=2)

add_para("3. 单元测试")
add_para("① 验证到达率 / 服务率边界条件。", indent_chars=2)
add_para("② 验证 c=1 与 c=10 等极端窗口数下系统行为。", indent_chars=2)
add_para("③ 与 M/M/c 理论公式对比，确认平均等待时间、利用率等指标在合理误差范围内。", indent_chars=2)

add_para("4. 个人交付物")
add_para("软件综合实训_24281118_杨大松_仿真引擎模块源代码.rar", indent_chars=2)
add_para("《软件综合实训_24281118_杨大松_单元测试报告》", indent_chars=2)
add_para("《软件综合实训_24281118_杨大松_开发阶段实训报告》", indent_chars=2)

# ============ 五、接口约定 ============
add_heading("五、模块间协作接口约定", level=1)
interfaces = [
    "1. 初始配置模块 → 仿真引擎模块：通过 Python 字典传递参数；字典键名与 config.json 字段一一对应。",
    "2. 仿真引擎模块 → 数据分析与优化模块：通过 Pandas DataFrame 传递仿真过程数据，"
    "列名固定为 [\"timestamp\", \"queue_length\", \"wait_time\", \"window_utilization\", \"free_seats\", \"student_path\"]。",
    "3. 数据分析与优化模块 → 结果展示界面：以字典 + matplotlib Figure 对象的形式返回，便于界面直接渲染。",
    "4. 全局：所有模块入口函数禁止依赖全局变量，方便单独测试。",
]
for t in interfaces:
    add_para(t)

# ============ 六、协作与进度管理机制 ============
add_heading("六、协作与进度管理机制", level=1)
collab = [
    "1. 代码协作：Git 分支开发（feature/config、feature/engine、feature/analysis），由组长合并到 master，关键节点打 tag。",
    "2. 进度同步：沿用立项阶段成功经验，每晚 21:00 微信群同步当日进展、问题与次日计划。",
    "3. 联调节奏：每完成一个模块即与已完成模块联调一次，避免最终集成阶段集中爆发问题。",
    "4. 文档同步：每位成员在本人模块完成的同一天内提交对应的源代码说明文档草稿，由组长统一审阅与汇总。",
]
for t in collab:
    add_para(t)

# ============ 七、风险与应对 ============
add_heading("七、风险与应对", level=1)
risks = [
    "1. 风险：仿真引擎与分析模块接口变更可能波及对方。应对：接口约定一经确定即纳入文档，变更必须经组长同意并通知所有人。",
    "2. 风险：matplotlib 中文字体在不同环境下可能乱码。应对：统一通过 matplotlib_rc.py 配置字体，并在交付前于 Windows / macOS 各测试一次。",
    "3. 风险：开发期间出现成员病假或考试冲突。应对：组长根据进度看板动态调整任务，必要时由组长承接关键路径任务以保证整体节点。",
]
for t in risks:
    add_para(t)

# ============ 落款 ============
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run("03 组")
set_run_font(r, "宋体", 11, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run("2026 年 4 月 27 日")
set_run_font(r, "宋体", 11)

import os

out_dir = "过程记录文件"
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "《03_小组开发任务划分说明》.docx")
doc.save(out)
print("OK:", out)
