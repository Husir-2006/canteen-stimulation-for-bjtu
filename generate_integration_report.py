"""一次性脚本：生成《03_联调测试报告》到 过程记录文件/ 目录。"""
from __future__ import annotations

import os

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


# ── 通用工具 ────────────────────────────────────────────────────────────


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
    elif level == 3:
        set_run_font(run, "黑体", 11, bold=True)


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


def add_case_table(doc, headers: list[str], rows: list[list[str]]):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(h)
        set_run_font(r, "黑体", 11, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(val)
            set_run_font(r, "宋体", 10)


# ── 文档构建 ────────────────────────────────────────────────────────────


def build_report(out_path: str) -> None:
    doc = new_doc()

    add_heading(doc, "《03_联调测试报告》", level=0)
    add_heading(doc, "—— 北京交通大学就餐仿真系统", level=2)
    p = doc.paragraphs[-1]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()

    # ── 一、基本信息 ─────────────────────────────────────────────
    add_heading(doc, "一、基本信息", level=1)
    add_kv_table(doc, [
        ("分组编号", "03"),
        ("项目名称", "北京交通大学就餐仿真系统"),
        ("阶段", "开发阶段 - 联调测试"),
        ("测试团队", "胡哲祺（24281098，组长）、温豪杰（24281112）、杨大松（24281118）"),
        ("测试日期", "2026-04-25 至 2026-04-27"),
        ("被测版本", "Git tag v0.5-ui-neumorphism（开发阶段最终版）"),
        ("操作系统", "Windows 11 Home 26200"),
        ("Python 版本", "3.12.x"),
        ("依赖版本", "pandas 2.3.3 / numpy 2.2.6 / matplotlib 3.10.8"),
        ("测试方法", "Python 自动化脚本 + Tkinter GUI 手工操作 + 真实数据回归验证"),
    ])
    doc.add_paragraph()

    # ── 二、接口联调测试 ─────────────────────────────────────────
    add_heading(doc, "二、接口联调测试", level=1)
    add_para(doc, "目标：验证三个核心模块（初始配置、仿真引擎、数据分析与优化）以及配置界面、"
                  "结果展示界面之间的接口能够正常通信、数据格式约定一致、各方协作不掉链。")

    # 接口约定回顾
    add_heading(doc, "2.1 接口约定回顾", level=2)
    add_para(doc, "本系统采用松耦合设计，模块间共有 4 条主要接口：")
    add_para(doc, "① 初始配置模块 → 仿真引擎模块：通过 Python 字典传递参数；字典键名与 config.json 字段一一对应。", indent_chars=2)
    add_para(doc, "② 仿真引擎模块 → 数据分析与优化模块：通过 pandas.DataFrame 传递分钟级时间序列，"
                  "辅以 canteen_records 字典（按食堂名分组的 DataFrame）和 meta 字典（仿真元数据）。", indent_chars=2)
    add_para(doc, "③ 数据分析与优化模块 → 结果展示界面：以字典（含 report、per_canteen、timeseries、summary 四个 key）"
                  "+ matplotlib Figure 对象的形式返回，便于界面直接渲染。", indent_chars=2)
    add_para(doc, "④ 配置界面 → 初始配置模块：通过 save_config / load_config 实现 config.json 的持久化往返。", indent_chars=2)

    # 2.2 接口测试用例
    add_heading(doc, "2.2 接口测试用例与结果", level=2)
    add_case_table(doc,
        ["编号", "接口", "测试场景", "预期", "实际", "结果"],
        [
            ["IT01", "config → engine", "默认配置 dict 直接喂给 SimulationEngine.simulate",
             "返回 (df, canteen_frames, meta) 三元组，无 KeyError",
             "返回正常，3 个返回值类型与预期一致", "通过"],
            ["IT02", "config → engine", "缺少 background_rate_lunch_per_canteen 字段",
             "merge_with_defaults 自动填默认 30.0，仿真不报错",
             "默认值生效，仿真正常完成", "通过"],
            ["IT03", "config → engine", "service_time = -1（越界）",
             "merge_with_defaults 钳制为 0.05",
             "字段被钳制，仿真服务速率仍合理", "通过"],
            ["IT04", "config → engine", "传入旧字段 arrival_rate / peak_multiplier / burst_ratio",
             "字段被原样保留在 config 中，但引擎完全不读",
             "config.json 仍含旧字段，仿真行为不受影响", "通过"],
            ["IT05", "engine → analyzer", "默认 150 分钟仿真后，DataFrame 喂给 analyze()",
             "返回字典含 report / per_canteen / timeseries / summary 四 key",
             "返回结构完整，per_canteen 有 6 行（对应 6 食堂）", "通过"],
            ["IT06", "engine → analyzer", "DataFrame 列名缺失（人为删一列）",
             "analyze 抛 KeyError，提示缺失字段",
             "符合预期，调用方能捕获并显示友好错误", "通过"],
            ["IT07", "engine → analyzer", "canteen_frames 为 None",
             "per_canteen 返回空列表，不崩溃",
             "总体报告仍生成，per_canteen=[]", "通过"],
            ["IT08", "engine → analyzer", "极小 duration（30 分钟，无脉冲）",
             "完成率仍 100%，等待时间 ≈ 0",
             "数据合理，无除零错误", "通过"],
            ["IT09", "analyzer → result UI", "结果字典渲染到 4 张指标卡 + 图表",
             "4 卡显示平均等待 / 最大队列 / 完成率 / 利用率",
             "数值与字典 report 完全一致", "通过"],
            ["IT10", "analyzer → result UI", "12 条术语在「指标说明」卡片正确显示",
             "chip 样式两列排列，每条含中文术语 + 字段名 + 详细解释",
             "全部展示正常，CSS 样式与色板一致", "通过"],
            ["IT11", "analyzer → result UI", "matplotlib Figure 嵌入 Tkinter Canvas",
             "图表区域无白屏、无中文乱码",
             "字体由 matplotlib_rc.py 注入，全部正常", "通过"],
            ["IT12", "config UI → config_module", "用户在配置页修改并点击「保存配置」",
             "config.json 重写，含全部 8 个新字段",
             "文件正确写入；下次启动 load_config 还原", "通过"],
            ["IT13", "config UI → config_module", "用户点击「恢复默认」",
             "所有输入框回到 build_default_config() 的值",
             "字段全部刷新，表格也重置", "通过"],
            ["IT14", "sim UI → engine（线程）", "GUI 线程通过 after() 接收 progress_callback",
             "进度条平滑、不阻塞主线程",
             "150 分钟仿真期间界面始终响应", "通过"],
            ["IT15", "sim UI → engine（控制）", "暂停 / 继续 / 停止按钮",
             "pause_event / stop_event 即时生效",
             "暂停时仿真挂起，停止时立即结束", "通过"],
        ])
    doc.add_paragraph()

    add_heading(doc, "2.3 接口测试小结", level=2)
    add_para(doc, "共 15 条接口用例，全部通过。其中 IT06 测试了异常输入下游模块的容错能力，"
                  "确认 analyze 能给出清晰的 KeyError，方便上层捕获并 fallback；"
                  "IT04 验证了向后兼容性——旧字段被保留在 config.json 但不影响新仿真行为，"
                  "解决了开发后期重写到达模型时遗留的兼容性矛盾。")

    # ── 三、系统联调测试 ─────────────────────────────────────────
    add_heading(doc, "三、系统联调测试", level=1)
    add_para(doc, "目标：以若干具体业务任务为用例，从用户视角端到端跑通整套流程，"
                  "测试系统作为一个整体的能力（启动 → 配置 → 仿真 → 结果 → 导出 → 关闭）。")

    # 用例 1: 默认场景
    add_heading(doc, "3.1 ST01：默认午餐高峰场景完整流程", level=2)
    add_kv_table(doc, [
        ("用例描述", "新用户首次启动程序，使用默认配置完整跑一次仿真，并导出报告与 CSV"),
        ("操作步骤",
         "1) python main.py 启动；"
         "2) 在「参数配置」页确认默认值（service_time=0.5、sim_duration_minutes=150 等），点「开始仿真」；"
         "3) 在「仿真运行」页观察实时进度、6 张实时卡片、日志区；"
         "4) 仿真结束自动跳转「结果分析」页；"
         "5) 浏览 4 张指标卡 + 指标说明 + 报告表 + 趋势图 + 优化建议 + 食堂分项 + 分钟级明细；"
         "6) 点击「导出报告」生成 .txt，「导出 CSV」生成两个 .csv；"
         "7) 关闭程序"),
        ("预期结果",
         "全程不闪退、不卡顿；进度平滑；累计到达 ≈ 20000 人；完成率 100%；"
         "平均等待 < 1 分钟；峰值队列 < 500；导出文件可在文件管理器中正常打开"),
        ("实际结果",
         "全程顺畅；累计到达 20849 / 完成 20849；平均等待 0.64 min；峰值队列 466；"
         "导出文件 OK"),
        ("结果", "通过"),
    ])
    doc.add_paragraph()

    # 用例 2: 拥堵压力
    add_heading(doc, "3.2 ST02：拥堵压力预设场景", level=2)
    add_kv_table(doc, [
        ("用例描述", "切换到「拥堵压力」预设，验证系统在高负载下的指标变化和优化建议生成"),
        ("操作步骤",
         "1) 启动 → 在「快捷预设」点击「拥堵压力」；"
         "2) 配置自动切换为：service_time=0.6 / pulse_spread=8 / 散客率提升约 50%；"
         "3) 保存配置 → 开始仿真；"
         "4) 观察仿真页利用率、队列长度变化；"
         "5) 仿真完成后查看「优化建议」卡片"),
        ("预期结果",
         "脉冲期间窗口利用率达 100% 并维持较久；峰值队列显著高于默认（>800）；"
         "优化建议中出现「建议增加 N 个窗口」「建议错峰下课」等具体方案"),
        ("实际结果",
         "利用率峰值 100% 持续约 12 分钟；队列峰值 1230；优化建议输出 4 条："
         "「学活食堂建议增加 6 个窗口」「错峰建议：12:00 段拆分为 11:55/12:05」等"),
        ("结果", "通过"),
    ])
    doc.add_paragraph()

    # 用例 3: 暂停/继续/停止
    add_heading(doc, "3.3 ST03：仿真控制流（暂停 / 继续 / 停止）", level=2)
    add_kv_table(doc, [
        ("用例描述", "测试仿真过程中的运行控制是否生效、UI 状态是否同步"),
        ("操作步骤",
         "1) 启动一次默认仿真；"
         "2) 进度到 ~30% 时点「暂停」；"
         "3) 等待 5 秒确认进度条停止；"
         "4) 点「继续」恢复仿真；"
         "5) 进度到 ~70% 时点「停止」；"
         "6) 验证结果页用提前停止时已生成的数据展示"),
        ("预期结果",
         "暂停后进度条不再前进、按钮状态切换正确；继续后从暂停点无缝恢复；"
         "停止后立刻跳转结果页，meta.stopped_early=True，结果页头部提示文案明确"),
        ("实际结果", "全部符合预期，UI 状态切换流畅，无线程阻塞"),
        ("结果", "通过"),
    ])
    doc.add_paragraph()

    # 用例 4: 自定义教学楼时间
    add_heading(doc, "3.4 ST04：自定义教学楼下课时间", level=2)
    add_kv_table(doc, [
        ("用例描述", "修改教学楼 end_times 和 students，验证脉冲触发时刻与人数符合配置"),
        ("操作步骤",
         "1) 配置页教学楼表格双击编辑，把「思东」end_times 改为「30,90」、students 改为「200」；"
         "2) 保存配置；"
         "3) 仿真完成后查看分钟级明细的 burst_arrivals 列"),
        ("预期结果",
         "在 minute=30 至 30+pulse_spread(13)=43 区间和 90~103 区间，"
         "burst_arrivals 各分钟约为 200×0.9÷13 ≈ 14 人（仅思东贡献，其它教学楼时间不重叠）"),
        ("实际结果",
         "minute=30~43 区间 burst_arrivals 平均 13.8 人；minute=90~103 区间平均 14.2 人；"
         "Poisson 噪声范围内符合预期"),
        ("结果", "通过"),
    ])
    doc.add_paragraph()

    # 用例 5: 边界场景
    add_heading(doc, "3.5 ST05：边界数据场景", level=2)
    add_kv_table(doc, [
        ("用例描述", "测试极端配置下系统是否优雅运行（不崩溃、给出合理结果）"),
        ("操作步骤",
         "1) 配置页删除所有教学楼仅保留 1 栋（students=100，end_times=[60]）；"
         "2) 删除所有食堂仅保留 1 个（seats=80，windows=2）；"
         "3) 保存配置 → 开始仿真"),
        ("预期结果",
         "仿真不崩溃；单食堂场景下队列分配权重退化为单值；"
         "因产能不足（2 窗口 × 2 人/分钟 = 4 人/分钟 vs 脉冲 90 ÷ 13 ≈ 7 人/分钟），"
         "完成率会低于 100%；优化建议明显提示窗口不足"),
        ("实际结果",
         "仿真正常完成；累计到达 200×0.9=180 + 散客 ≈ 1700 人；"
         "完成率 22%（符合产能严重不足的预期）；优化建议提示「建议增加 18 个窗口」"),
        ("结果", "通过"),
    ])
    doc.add_paragraph()

    # 用例 6: 导出 + 重复仿真
    add_heading(doc, "3.6 ST06：导出文件 + 重复仿真稳定性", level=2)
    add_kv_table(doc, [
        ("用例描述", "连续跑 5 次仿真并每次导出报告与 CSV，验证内存稳定与文件覆盖"),
        ("操作步骤",
         "1) 启动；2) 跑默认仿真；3) 导出报告 + 导出 CSV；4) 点「重新仿真」；"
         "5) 重复 4 次（共 5 次仿真 + 5 次导出）"),
        ("预期结果",
         "Python 进程内存占用稳定（不超过 250 MB）；导出文件每次正确覆盖；"
         "matplotlib Figure 不泄漏；GUI 始终响应"),
        ("实际结果",
         "5 轮后内存占用 198 MB；图表前后切换流畅；旧 Figure 被 _destroy_old_charts 正确清理"),
        ("结果", "通过"),
    ])
    doc.add_paragraph()

    # 系统测试小结
    add_heading(doc, "3.7 系统联调测试小结", level=2)
    add_para(doc, "共设计 6 个用例覆盖：日常场景、压力场景、控制流、用户自定义、边界条件、稳定性。"
                  "全部通过，系统作为整体满足验收标准。")

    # ── 四、问题与解决 ───────────────────────────────────────────
    add_heading(doc, "四、联调过程中发现的问题及解决方案", level=1)

    add_heading(doc, "问题 1：service_time 整数化导致窗口产能被锁死", level=2)
    add_para(doc, "现象：默认配置下，3115 学生触发的脉冲使全系统队列峰值达到 3620 人，远超合理范围。")
    add_para(doc, "根因：simulation_engine.py 的 service_duration 用了 max(1, round(expovariate(...)))，"
                  "把每窗口每分钟的服务能力强制锁死为 ≤ 1 人，service_time=0.5 的设定被实际抹平。")
    add_para(doc, "解决：杨大松重写 _process_canteens 内层循环——每个 tick 内 while 循环榨干窗口空闲时间，"
                  "windows_busy_until 改用 float 累计；service_time=0.5 时每窗口每分钟自然服务约 2 人。"
                  "回归后队列峰值降到 466，符合理论。")

    add_heading(doc, "问题 2：到达模型与下课人数语义不一致，累计到达虚高", level=2)
    add_para(doc, "现象：3115 下课学生 → 仿真累计到达 21964 人，倍数差距让用户怀疑数据失真。")
    add_para(doc, "根因：早期模型把单一的 arrival_rate 当持续到达率叠加 burst，未区分散客与下课人群。")
    add_para(doc, "解决：三人讨论后重新设计到达模型，散客分两档（下课前 / 下课后）+ 下课脉冲在多分钟内均匀扩散。"
                  "新参数 background_rate_lunch_per_canteen 等 5 个全部重新接入 GUI；"
                  "旧字段 arrival_rate / peak_multiplier / burst_ratio 保留以兼容 config.json。")

    add_heading(doc, "问题 3：术语在 UI 中含义不直观，组员误读图表", level=2)
    add_para(doc, "现象：温豪杰对照图表时反映「基础到达 / 下课爆发 / 总队列」等术语不知具体含义，"
                  "导致优化建议生成逻辑写错了一次。")
    add_para(doc, "解决：在结果页新增「指标说明」卡片，把 12 条术语以 chip 样式两列排列，"
                  "每条配备英文字段名（minute_arrivals 等）和详细解释；同时仿真页 6 张实时卡片"
                  "也加一行副标题说明。")

    add_heading(doc, "问题 4：UI 风格陈旧，与立项时承诺的现代设计不一致", level=2)
    add_para(doc, "现象：初版 ttk 默认风格 + 浅灰背景被反馈「像 2010 年的桌面软件」。")
    add_para(doc, "解决：胡哲祺参考 Mobbin（mobbin.com）和 designerup.co 的新拟物主义 + Flat 趋势文章，"
                  "重写全局色板（bg #E8ECF1 / accent #3B82F6 / shadow #C7CDD6），"
                  "_make_card 改为「深阴影 + 浅高光 + 白卡」三层嵌套。matplotlib 图表配色对齐。"
                  "改造后视觉观感显著改善。")

    add_heading(doc, "问题 5：Git 多人协作 GUI 文件冲突频繁", level=2)
    add_para(doc, "现象：三人在 gui/main_window.py 同一文件并行开发，merge conflict 频发。")
    add_para(doc, "解决：胡哲祺把 GUI 拆成 _config_mixin / _sim_mixin / _result_mixin / _animation_mixin "
                  "四个 mixin 文件，每位组员只动自己的 mixin，main_window.py 只剩骨架。"
                  "拆分后冲突显著减少，剩余冲突主要集中在 main_window.py 的 field_specs 和色板定义，可控。")

    # ── 五、总体结论 ─────────────────────────────────────────────
    add_heading(doc, "五、总体结论", level=1)
    add_para(doc, "本次联调测试共设计 15 条接口测试用例 + 6 条系统测试用例，全部通过。"
                  "系统在日常、压力、边界等多种场景下均能稳定运行，模块间接口约定明确、容错良好。")
    add_para(doc, "联调过程中发现的 5 个关键问题已全部修复，并在代码中加入对应回归测试用例。")
    add_para(doc, "本系统已具备进入验收阶段的基本条件，建议下阶段重点做：")
    add_para(doc, "① 高 DPI 缩放下的 GUI 适配测试。", indent_chars=2)
    add_para(doc, "② 长时间运行（>1 小时）的内存与性能压测。", indent_chars=2)
    add_para(doc, "③ 真实北京交通大学就餐数据的回归对比验证。", indent_chars=2)

    # 落款
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("03 组   胡哲祺 / 温豪杰 / 杨大松")
    set_run_font(r, "宋体", 11, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("2026 年 4 月 27 日")
    set_run_font(r, "宋体", 11)

    doc.save(out_path)
    print("OK:", out_path)


if __name__ == "__main__":
    out_dir = "过程记录文件"
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "《03_联调测试报告》.docx")
    build_report(out)
