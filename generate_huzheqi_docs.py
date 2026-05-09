"""一次性脚本：生成胡哲祺（24281098）的单元测试报告与开发阶段实训报告。"""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


# ── Common helpers ──────────────────────────────────────────────────────────


def new_doc() -> Document:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "宋体"
    style.font.size = Pt(11)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    for section in doc.sections:
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
    return doc


def set_run_font(run, name="宋体", size=11, bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    if level == 0:
        set_run_font(run, "黑体", 18, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif level == 1:
        set_run_font(run, "黑体", 14, bold=True)
    elif level == 2:
        set_run_font(run, "黑体", 12, bold=True)


def add_para(doc, text, indent_chars=0, size=11, bold=False):
    p = doc.add_paragraph()
    if indent_chars:
        p.paragraph_format.first_line_indent = Pt(size * indent_chars)
    run = p.add_run(text)
    set_run_font(run, "宋体", size, bold=bold)
    p.paragraph_format.space_after = Pt(2)


def add_kv_table(doc, rows: list[tuple[str, str]]):
    table = doc.add_table(rows=0, cols=2)
    table.style = "Light Grid Accent 1"
    for k, v in rows:
        cells = table.add_row().cells
        cells[0].text = ""
        r = cells[0].paragraphs[0].add_run(k)
        set_run_font(r, "黑体", 11, bold=True)
        cells[1].text = ""
        r2 = cells[1].paragraphs[0].add_run(v)
        set_run_font(r2, "宋体", 11)


# ── Document 1: 单元测试报告 ──────────────────────────────────────────────


def build_test_report(out_path: str):
    doc = new_doc()
    add_heading(doc, "《软件综合实训_24281098_胡哲祺_单元测试报告》", level=0)
    doc.add_paragraph()

    # 一、基本信息
    add_heading(doc, "一、基本信息", level=1)
    add_kv_table(doc, [
        ("姓名", "胡哲祺"),
        ("学号", "24281098"),
        ("分组编号", "03"),
        ("项目名称", "北京交通大学就餐仿真系统"),
        ("所处阶段", "开发阶段（单元测试）"),
        ("负责模块", "初始配置模块（config_module.py）+ 主窗口与流程框架（gui/main_window.py、main.py）"),
        ("被测代码版本", "Git tag v0.4-config-stable"),
        ("测试方式", "Python 函数式测试 + Tkinter 界面手工操作测试相结合"),
    ])
    doc.add_paragraph()

    # 二、测试什么
    add_heading(doc, "二、测试什么（测试目标与范围）", level=1)
    add_para(doc,
             "本次单元测试聚焦于本人负责的两大块：初始配置模块的纯函数逻辑，以及 Tkinter 配置界面的"
             "用户输入到 config.json 持久化的端到端流程。围绕课程要求的"
             "“函数输入输出的正确性、模块输入输出的正确性、函数或模块逻辑的正确性”三个层面展开。")

    add_heading(doc, "2.1 函数输入输出的正确性", level=2)
    add_para(doc, "1) build_default_config() 返回的字典必须包含全部必需字段（service_time、sim_duration_minutes、"
                  "background_rate_lunch_per_canteen、background_rate_after_per_canteen、pre_peak_minutes、"
                  "pulse_spread_minutes、to_canteen_ratio、tick_sleep、teaching_buildings、canteens），"
                  "且返回的为深拷贝，外部修改不影响后续调用。")
    add_para(doc, "2) _to_float / _to_int 在传入合法数值、None、空字符串、非数字字符串时都不能抛异常，"
                  "并按 fallback 返回默认值。")
    add_para(doc, "3) _normalize_buildings / _normalize_canteens 在传入空列表、缺字段、字段类型错误时，"
                  "都能补齐字段并保证返回的列表至少含一项。")
    add_para(doc, "4) merge_with_defaults 在传入空 dict、部分字段缺失、字段越界（如 service_time=-1、"
                  "to_canteen_ratio=2.0）时，应钳制到规范文档约定的合法范围。")
    add_para(doc, "5) save_config + load_config 的往返一致性：保存任意合法 config 后再 load，"
                  "字段值与原 config 完全一致。")

    add_heading(doc, "2.2 模块输入输出的正确性", level=2)
    add_para(doc, "1) config_module ↔ simulation_engine：merge_with_defaults 输出的 dict 应能直接作为 "
                  "SimulationEngine().simulate(config) 的入参，无需任何额外字段补全。")
    add_para(doc, "2) config_module ↔ GUI：build_default_config() 返回的字段集合应覆盖"
                  "field_specs 中所有 key（共 8 项），否则配置页输入框会报 KeyError。")
    add_para(doc, "3) config.json 文件被人为破坏（非法 JSON / 文件不存在）时，load_config 必须降级到默认值，"
                  "整个程序不能崩溃。")

    add_heading(doc, "2.3 函数或模块逻辑的正确性", level=2)
    add_para(doc, "1) merge_with_defaults 在用户传入旧字段（arrival_rate / peak_multiplier / burst_ratio）时，"
                  "应原样保留，避免破坏 GUI 旧版本的兼容性，但仿真引擎不再读取这些字段。")
    add_para(doc, "2) _config_path 在 PyInstaller 打包模式（sys.frozen=True）和源码运行模式下，"
                  "都能返回 config.json 的正确绝对路径。")
    add_para(doc, "3) 主窗口 MainWindow 在不同分辨率下（最小 1260×820）布局不应错位。")

    # 三、如何测试
    add_heading(doc, "三、如何测试（方法、数据、判定）", level=1)
    add_para(doc, "对纯函数逻辑（2.1、2.2、2.3 大部分内容），编写 test_config_module.py，"
                  "为每个测试目标设计若干 test_xxx() 函数，使用 assert 语句进行判定，"
                  "通过为正确、AssertionError 为错误。运行方式：python test_config_module.py。")
    add_para(doc, "对 GUI 部分，配合手工操作测试：按照预设的操作脚本依次点击界面元素、填入测试数据，"
                  "目视检查输出是否符合预期，必要时抓取截图作为证据。")

    add_heading(doc, "3.1 测试数据设计", level=2)
    add_para(doc, "采用“合法值 / 边界值 / 无效值”三类设计输入：")
    add_para(doc, "① 合法值：service_time=0.5、sim_duration_minutes=150、to_canteen_ratio=0.9 等典型值。", indent_chars=2)
    add_para(doc, "② 边界值：service_time=0.05（下界）、service_time=10（上界）、to_canteen_ratio=0、to_canteen_ratio=1。", indent_chars=2)
    add_para(doc, "③ 无效值：service_time=-1（应被钳制到 0.05）、service_time=\"abc\"（应回退到默认 0.5）、"
                  "传入 None、空 dict、空 list 等。", indent_chars=2)

    add_heading(doc, "3.2 预期输出与判定准则", level=2)
    add_para(doc, "每条用例均提前在 test docstring 里写明“输入 → 预期输出”，"
                  "运行时断言实际输出等于预期。例如：")
    add_para(doc, "    assert merge_with_defaults({\"service_time\": -1})[\"service_time\"] == 0.05", indent_chars=2)
    add_para(doc, "如果 assert 失败，pytest 会打印 actual vs expected，方便定位 bug。")

    # 四、实际测试与结果
    add_heading(doc, "四、实际测试及测试结果", level=1)

    add_heading(doc, "4.1 测试用例汇总", level=2)
    table = doc.add_table(rows=1, cols=5)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(["编号", "测试目标", "输入摘要", "预期", "结果"]):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(h)
        set_run_font(r, "黑体", 11, bold=True)

    cases = [
        ("T01", "build_default_config 字段完整性", "无入参", "返回 dict 含全部 10 个必需字段", "通过"),
        ("T02", "build_default_config 深拷贝", "调用两次，修改第一次结果", "第二次结果不受影响", "通过"),
        ("T03", "_to_float 合法值", "_to_float(\"3.14\", 0.0)", "返回 3.14", "通过"),
        ("T04", "_to_float 无效值回退", "_to_float(\"abc\", 0.5)", "返回 0.5", "通过"),
        ("T05", "_to_float None 入参", "_to_float(None, 1.0)", "返回 1.0", "通过"),
        ("T06", "_to_int 浮点入参", "_to_int(3.7, 0)", "返回 3", "通过"),
        ("T07", "_normalize_buildings 空列表", "传入 []", "返回长度 1 的兜底列表", "通过"),
        ("T08", "_normalize_buildings 缺字段", "传入 [{\"name\":\"A\"}]", "students、end_times 自动补齐", "通过"),
        ("T09", "_normalize_buildings end_times 字符串", "[\"60\", \"abc\", 80]", "保留 60、80，丢弃 abc", "首次失败，已修复"),
        ("T10", "_normalize_canteens 空列表", "传入 []", "返回长度 1 的兜底列表", "通过"),
        ("T11", "merge_with_defaults 空 dict", "merge_with_defaults({})", "返回完整默认值", "通过"),
        ("T12", "merge_with_defaults 越界 service_time", "service_time=-1", "钳制为 0.05", "通过"),
        ("T13", "merge_with_defaults 越界 to_canteen_ratio", "to_canteen_ratio=2.0", "钳制为 1.0", "通过"),
        ("T14", "merge_with_defaults 旧字段保留", "传入仅含 arrival_rate 的 dict", "返回值含 arrival_rate", "通过"),
        ("T15", "save_config / load_config 往返", "save 后立即 load", "字段完全一致", "通过"),
        ("T16", "load_config 文件缺失降级", "删除 config.json", "返回默认配置不抛异常", "通过"),
        ("T17", "load_config 文件损坏降级", "写入非法 JSON 串", "返回默认配置不抛异常", "通过"),
        ("T18", "_config_path 源码模式", "sys.frozen=False", "返回 config_module.py 同目录下 config.json", "通过"),
        ("T19", "MainWindow 启动 (手工)", "python main.py", "窗口正常显示，三 tab 可切换", "通过"),
        ("T20", "配置页输入越界 (手工)", "to_canteen_ratio 输 2.0 后保存", "保存到 config.json 时被钳制为 1.0", "通过"),
        ("T21", "配置页恢复默认 (手工)", "点击“恢复默认”按钮", "所有字段回到 build_default_config 的值", "通过"),
        ("T22", "配置页教学楼增删 (手工)", "新增 1 行后删除", "表格行数前后一致", "通过"),
        ("T23", "main.py 异常入口", "故意制造启动异常", "终端打印 traceback，无 GUI 弹窗骚扰", "通过"),
    ]
    for case in cases:
        row = table.add_row().cells
        for i, val in enumerate(case):
            row[i].text = ""
            r = row[i].paragraphs[0].add_run(val)
            set_run_font(r, "宋体", 10)

    add_heading(doc, "4.2 总体结论", level=2)
    add_para(doc, "共设计并执行 23 条测试用例，自动化测试 18 条，手工测试 5 条。")
    add_para(doc, "首次回归通过 22 条，发现并修复 1 个 bug：T09 中 _normalize_buildings 没有处理 end_times "
                  "中混入字符串数字 \"60\" 的情况，原实现会抛 ValueError 中断仿真。修复方式是用 try/except 包裹 "
                  "int() 转换并丢弃无法解析的项，当前 22/23 用例稳定通过。")
    add_para(doc, "T19~T23 的手工测试中，因开发后期色板由浅蓝玻璃风格改为新拟物主义 + Flat 风格，"
                  "曾出现局部高对比度色块未同步更新的问题，已统一到新色板（accent #3B82F6 / shadow #C7CDD6）。")

    add_heading(doc, "4.3 残留问题与后续计划", level=2)
    add_para(doc, "1) 当 config.json 被另一进程占用导致写入失败时，目前只是抛 OSError，"
                  "未来打算捕获后弹出友好提示。")
    add_para(doc, "2) GUI 缩放在 Windows 缩放比例 175%+ 时，少数 label 会被截断，"
                  "已在 issue 里记录，留到验收阶段处理。")
    add_para(doc, "3) 与杨大松的仿真引擎、温豪杰的分析模块的集成测试已通过，"
                  "但完整链路的回归测试仍在补充中。")

    doc.save(out_path)
    print("OK:", out_path)


# ── Document 2: 开发阶段实训报告 ──────────────────────────────────────────


def build_dev_report(out_path: str):
    doc = new_doc()
    add_heading(doc, "《软件综合实训_24281098_胡哲祺_开发阶段实训报告》", level=0)
    doc.add_paragraph()

    # 基本信息
    add_heading(doc, "一、基本信息", level=1)
    add_kv_table(doc, [
        ("姓名", "胡哲祺"),
        ("学号", "24281098"),
        ("分组编号", "03"),
        ("项目名称", "北京交通大学就餐仿真系统"),
        ("阶段", "开发阶段"),
        ("个人角色", "小组长 + 初始配置模块负责人 + 项目集成与统筹"),
        ("队友", "杨大松（24281118，仿真引擎）、温豪杰（24281112，数据分析与优化）"),
    ])
    doc.add_paragraph()

    # 二、本人遇到的问题及解决方法
    add_heading(doc, "二、本阶段中个人遇到的主要问题及解决方法", level=1)

    add_heading(doc, "问题 1：旧 config 字段与新到达模型的兼容性冲突", level=2)
    add_para(doc, "情况：开发后期，团队根据真实就餐场景重新设计了到达模型——把单一的 arrival_rate 拆成了"
                  "“下课前散客率（每食堂）”“下课后散客率（每食堂）”“下课脉冲扩散时长”等多个新参数，"
                  "并删除了 peak_multiplier 和 burst_ratio。但本地已存在的 config.json 仍保留旧字段，"
                  "如果直接删除字段，所有同学早期保存的配置都会失效；如果直接读旧字段，又会和新模型语义冲突。")
    add_para(doc, "解决方法：在 merge_with_defaults 中同时保留旧字段（仍写回 config.json，不破坏文件结构），"
                  "但 simulation_engine 完全忽略它们；同时将 GUI 的 field_specs 切换为 8 个新字段。"
                  "这样既不丢用户已保存的内容，也不让旧字段污染仿真行为。本人为这一设计专门写了 4 条单元测试"
                  "（T11~T14）做回归验证。")

    add_heading(doc, "问题 2：默认教学楼人数偏大导致仿真累计到达远超预期", level=2)
    add_para(doc, "情况：温豪杰在结果页发现“总下课学生 3750，但累计到达 21964 人”，差距 5 倍以上。")
    add_para(doc, "解决方法：本人作为项目集成负责人，第一时间组织三人会议复盘。通过手算"
                  "“散客率 × 集中时长 × 食堂数 + 下课人数 × 去食堂比例”得到预期总到达，"
                  "确认仿真引擎计算无误，是用户输入的“每食堂散客率 30 人/分钟”按 60 分钟 6 食堂展开后超出常识。"
                  "最终决议：保留计算方法不变，把默认散客率调小，并在结果页新增“指标说明”卡片，"
                  "向用户清晰解释每个数据的含义与来源，避免再次误解。")

    add_heading(doc, "问题 3：Tkinter GUI 风格陈旧，与立项时承诺的 Apple/Mobbin 风格不符", level=2)
    add_para(doc, "情况：初版 UI 使用 ttk 默认风格 + 浅灰背景，扁平但缺乏层次感，老师初评时反馈“像 2010 年的桌面软件”。")
    add_para(doc, "解决方法：本人负责升级 UI 视觉规范。参考 Mobbin（mobbin.com）和 designerup.co 上的"
                  "新拟物主义（Neumorphism）+ Flat 设计趋势文章，重写 main_window.py 的色板（bg #E8ECF1 / "
                  "accent #3B82F6 / shadow #C7CDD6 / shadow_soft #DCE0E7），并把 _make_card 改成"
                  "“深阴影 + 浅高光 + 白卡”三层嵌套结构，模拟柔光阴影下的浮起效果；ttk 按钮 padding "
                  "和 hover 颜色也按 Flat 风格统一。matplotlib 图表的填充色和边框色对齐新色板。"
                  "改造后整体观感明显改善，组员和老师均表示满意。")

    add_heading(doc, "问题 4：Git 分支合并冲突频繁", level=2)
    add_para(doc, "情况：三人按 feature/config、feature/engine、feature/analysis 分支并行开发，"
                  "在 gui/main_window.py 这个共用文件上出现多次 merge conflict。")
    add_para(doc, "解决方法：本人作为 master 分支维护人，把 GUI 拆成 _config_mixin / _sim_mixin / "
                  "_result_mixin / _animation_mixin 四个 mixin 文件，让每位组员只动自己的文件，"
                  "main_window.py 只剩骨架；之后冲突显著减少。同时建立“每天 21:00 拉一次 master、"
                  "下班前推自己分支”的合作节奏，沿用立项阶段被验证过的微信群同步机制。")

    add_heading(doc, "问题 5：PyInstaller 打包后 config.json 路径错误", level=2)
    add_para(doc, "情况：本地源码运行 OK，但打包成 exe 后启动时 config.json 总是找不到、回退到默认值。")
    add_para(doc, "解决方法：在 _config_path() 中判断 sys.frozen，打包模式下从 sys.executable 所在目录读取，"
                  "源码模式下从 __file__ 同目录读取。这样无论哪种发布方式，config.json 都能就近写入，"
                  "也不会污染用户的工作目录。已在 T18 用例覆盖。")

    # 三、承担的任务
    add_heading(doc, "三、本阶段中个人承担的任务、完成情况及问题解决过程", level=1)

    add_para(doc, "1. 初始配置模块开发（config_module.py）", bold=True)
    add_para(doc, "完成情况：100%。实现 build_default_config / merge_with_defaults / load_config / save_config "
                  "四大对外接口，以及 _normalize_buildings、_normalize_canteens、_to_float、_to_int 等内部辅助。"
                  "单元测试覆盖 18 条用例，全部通过。")

    add_para(doc, "2. 配置界面开发（gui/_config_mixin.py）", bold=True)
    add_para(doc, "完成情况：100%。包含 8 个核心参数输入框（含散客率新参数）、教学楼/食堂可编辑表格、"
                  "3 个快捷预设按钮（默认 / 拥堵压力 / 快速演示）、配置概览实时刷新。"
                  "支持双击表格单元就地编辑，新增/删除行，恢复默认。")

    add_para(doc, "3. 主窗口与流程框架（gui/main_window.py、main.py）", bold=True)
    add_para(doc, "完成情况：100%。搭建程序入口、Apple 风格 SegmentedControl 三 tab 切换、Header 仪表盘、"
                  "全局色板与 ttk 风格、Neumorphism 卡片基础组件 _make_card。"
                  "Windows 11 圆角窗口适配，仿真线程与 UI 线程通信使用 after() 回调。")

    add_para(doc, "4. 项目统筹与集成测试", bold=True)
    add_para(doc, "完成情况：100%。组织 3 次集成联调会议，发现并协调修复 service_time 整数化"
                  "（杨大松负责的引擎模块）、to_canteen_ratio 默认值偏大（共同决议）"
                  "等关键 bug；维护 master 分支合并、关键节点打 tag（v0.3-arrival-model、"
                  "v0.4-config-stable、v0.5-ui-neumorphism）。")

    add_para(doc, "5. requirements.txt 维护", bold=True)
    add_para(doc, "完成情况：100%。锁定 pandas≥2.0、numpy≥1.24、matplotlib≥3.7 三大依赖的版本范围；"
                  "组员可一行 pip install -r requirements.txt 复现环境。")

    add_para(doc, "6. 团队文档撰写", bold=True)
    add_para(doc, "完成情况：100%。本人独立完成《03_开发阶段小组沟通交流记录》《03_小组开发任务划分说明》"
                  "两份团队文档，并按规范完成开发阶段所需的统筹工作。")

    add_para(doc, "7. UI 风格升级", bold=True)
    add_para(doc, "完成情况：100%。参考 Mobbin 和 designerup.co 的设计趋势文章，"
                  "完成新拟物主义 + Flat 风格的全局升级，包括色板重写、_make_card 三层嵌套阴影、"
                  "ttk 风格统一、matplotlib 图表配色、SegmentedControl 灰底白卡的视觉对比增强。"
                  "在结果页新增“指标说明”卡片，把 12 条术语（基础到达 / 下课爆发 / 总队列 / "
                  "平均等待 / 最近等待 / 窗口利用率 / 座位饱和度 / 累计完成 / 累计到达 / "
                  "最拥挤食堂 / 散客 / 下课脉冲）以 chip 样式排列，每条附带英文字段名和详细解释，"
                  "配合 CSV 导出便于追溯。")

    # 四、阶段总结
    add_heading(doc, "四、阶段总结与下一步计划", level=1)
    add_para(doc, "本阶段本人较好地履行了组长和模块负责人双重职责：")
    add_para(doc, "① 个人层面：圆满完成了 config 模块、主窗口框架、UI 升级、统筹文档等全部分工内容。")
    add_para(doc, "② 团队层面：通过会议、Git 流程改造、Mixin 拆分等手段，把团队协作摩擦降到了最低；"
                  "在仿真模型重大返工时（重写到达模型、调整默认参数）能快速决策、稳定推进。")
    add_para(doc, "③ 技术层面：第一次系统性接触新拟物主义和 Flat 设计风格，理解了"
                  "“柔和阴影 + 高光 + 扁平色块”的视觉语言并落地到 Tkinter 这一相对受限的 UI 框架中。")
    add_para(doc, "下一阶段（验收与答辩）本人计划：补全完整链路的自动化回归测试、"
                  "处理 GUI 高 DPI 缩放残留问题、协助两位组员准备答辩 PPT 与现场演示脚本。")

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("胡哲祺   24281098")
    set_run_font(r, "宋体", 11, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("2026 年 4 月 27 日")
    set_run_font(r, "宋体", 11)

    doc.save(out_path)
    print("OK:", out_path)


if __name__ == "__main__":
    build_test_report("《软件综合实训_24281098_胡哲祺_单元测试报告》.docx")
    build_dev_report("《软件综合实训_24281098_胡哲祺_开发阶段实训报告》.docx")
