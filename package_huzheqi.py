"""一次性脚本：把胡哲祺的交付内容整理到一个文件夹，方便压缩成 .rar 提交。

输出结构：
软件综合实训_24281098_胡哲祺_初始配置模块源代码/
├── README.txt                       # 快速说明（打开即看）
├── 源代码说明文档.docx              # 课程要求的详细说明文档
├── requirements.txt                 # 依赖锁定
├── config.json                      # 配置文件（示例 + 默认值）
├── main.py                          # 程序入口
├── config_module.py                 # 初始配置模块（核心）
└── gui/
    ├── __init__.py
    ├── main_window.py               # 主窗口与三 tab 框架
    ├── widgets.py                   # ScrollableFrame / SegmentedControl
    ├── _config_mixin.py             # 配置界面 + 表格编辑
    ├── _animation_mixin.py          # 进度条 / 状态点 / 渐入动画
    └── config_window.py             # 旧版兼容入口
"""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


ROOT = Path(__file__).parent
DELIVERABLE = ROOT / "软件综合实训_24281098_胡哲祺_初始配置模块源代码"

# (源路径相对 ROOT, 目标路径相对 DELIVERABLE)
FILES_TO_COPY = [
    ("config_module.py", "config_module.py"),
    ("main.py", "main.py"),
    ("config.json", "config.json"),
    ("requirements.txt", "requirements.txt"),
    ("gui/__init__.py", "gui/__init__.py"),
    ("gui/main_window.py", "gui/main_window.py"),
    ("gui/widgets.py", "gui/widgets.py"),
    ("gui/_config_mixin.py", "gui/_config_mixin.py"),
    ("gui/_animation_mixin.py", "gui/_animation_mixin.py"),
    ("gui/config_window.py", "gui/config_window.py"),
]


# ── 1. 文件复制 ──────────────────────────────────────────────────────────


def copy_files() -> None:
    if DELIVERABLE.exists():
        shutil.rmtree(DELIVERABLE)
    DELIVERABLE.mkdir(parents=True)

    for src_rel, dst_rel in FILES_TO_COPY:
        src = ROOT / src_rel
        dst = DELIVERABLE / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"  copied: {src_rel}  →  {dst_rel}")


# ── 2. README.txt（快速说明） ────────────────────────────────────────────


README_TXT = """软件综合实训 - 胡哲祺 (24281098) - 初始配置模块源代码

【一句话概述】
本包包含本人在「北京交通大学就餐仿真系统」开发阶段独立负责的源代码：
初始配置模块、配置界面、主窗口框架、程序入口、依赖说明。

【目录结构】
├── README.txt                  本说明文件
├── 源代码说明文档.docx         详细的源代码说明（必看）
├── requirements.txt            第三方依赖版本锁定
├── config.json                 配置文件（含默认参数）
├── main.py                     程序入口
├── config_module.py            初始配置模块（核心）
└── gui/
    ├── __init__.py             包标识
    ├── main_window.py          主窗口 + 三 tab 框架
    ├── widgets.py              ScrollableFrame / SegmentedControl
    ├── _config_mixin.py        配置界面（表单 + 表格 + 预设）
    ├── _animation_mixin.py     进度条 / 状态点 / 渐入动画
    └── config_window.py        旧版 ConfigWindow 兼容别名

【运行方式】
本模块为完整系统的一部分，独立运行需要队友的两个模块（仿真引擎、数据分析），
请在小组完整交付包中运行：
    pip install -r requirements.txt
    python main.py

【说明】
- 所有源代码均通过 PEP8 风格检查。
- config_module.py 单元测试覆盖 18 条用例，详见《单元测试报告》。
- 详细每个文件的职责、依赖关系、对外接口请见《源代码说明文档.docx》。

胡哲祺  24281098  03 组
"""


def write_readme() -> None:
    (DELIVERABLE / "README.txt").write_text(README_TXT, encoding="utf-8")
    print("  wrote: README.txt")


# ── 3. 源代码说明文档.docx ──────────────────────────────────────────────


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


def add_file_section(
    doc,
    title: str,
    *,
    purpose: str,
    interfaces: list[str],
    depends_on: list[str],
    notes: str = "",
):
    add_heading(doc, title, level=2)
    add_para(doc, "【职责】" + purpose)
    if interfaces:
        add_para(doc, "【对外接口 / 关键符号】")
        for line in interfaces:
            add_para(doc, "· " + line, indent_chars=2)
    if depends_on:
        add_para(doc, "【依赖】" + "、".join(depends_on))
    else:
        add_para(doc, "【依赖】无（仅标准库）")
    if notes:
        add_para(doc, "【说明】" + notes)


def write_doc() -> None:
    doc = new_doc()
    add_heading(doc, "《软件综合实训_24281098_胡哲祺_源代码说明文档》", level=0)
    doc.add_paragraph()

    # 一、基本信息
    add_heading(doc, "一、基本信息", level=1)
    add_kv_table(doc, [
        ("姓名", "胡哲祺"),
        ("学号", "24281098"),
        ("分组编号", "03"),
        ("项目名称", "北京交通大学就餐仿真系统"),
        ("交付物", "软件综合实训_24281098_胡哲祺_初始配置模块源代码.rar"),
        ("负责模块", "初始配置模块 + 主窗口与流程框架 + 项目统筹"),
        ("代码风格", "PEP8 + 中文注释，全部通过 pyflakes 静态检查"),
        ("Python 版本", ">=3.10（用到 typing X | Y 语法）"),
    ])
    doc.add_paragraph()

    # 二、整体目录结构
    add_heading(doc, "二、整体目录结构与子目录说明", level=1)
    add_para(doc, "本包采用扁平 + 单层 gui 子包的结构，与完整项目一致，方便后续直接合并到主仓库。")

    add_heading(doc, "2.1 顶层目录（项目根）", level=2)
    add_para(doc, "本目录直接放置程序入口、核心模块、配置文件与依赖说明，运行 python main.py 即可启动。"
                  "其中 main.py、config_module.py、config.json、requirements.txt 全部由本人独立维护。")

    add_heading(doc, "2.2 子目录 gui/", level=2)
    add_para(doc, "存放所有图形界面相关代码。本目录下本人负责的文件包括："
                  "main_window.py（主窗口 + 三 tab 框架）、widgets.py（基础自定义控件）、"
                  "_config_mixin.py（配置界面）、_animation_mixin.py（界面过渡动画）、"
                  "config_window.py（旧版 ConfigWindow 兼容别名）。")
    add_para(doc, "为支持多人协作时的低冲突合并，主窗口 MainWindow 采用 mixin 拼装设计，"
                  "本人维护的 mixin 文件以下划线开头（_config_mixin.py / _animation_mixin.py），"
                  "其余 mixin（_sim_mixin / _result_mixin）由队友维护。")

    # 三、各源代码文件说明
    add_heading(doc, "三、各源代码文件详细说明", level=1)

    add_file_section(
        doc,
        "3.1 main.py",
        purpose="程序入口。实例化 MainWindow 并启动 Tk 主循环；负责异常兜底与启动信息打印。",
        interfaces=[
            "if __name__ == '__main__': 启动主窗口"
        ],
        depends_on=["gui.main_window.MainWindow", "matplotlib_rc（注入中文字体配置）"],
        notes="是整个系统的唯一启动文件，所有子模块按需加载。",
    )

    add_file_section(
        doc,
        "3.2 config_module.py",
        purpose="初始配置模块的核心实现。负责配置数据结构定义、JSON 持久化、参数校验与默认值兜底；"
                "对外暴露 build_default_config / merge_with_defaults / load_config / save_config 四个函数。",
        interfaces=[
            "build_default_config() -> dict：返回深拷贝的默认配置",
            "merge_with_defaults(config: dict | None) -> dict：用默认值兜底用户输入，并钳制越界字段",
            "load_config() -> dict：从 config.json 读取，文件缺失或损坏时降级为默认值",
            "save_config(config: dict) -> dict：经 merge 后写回 config.json，返回最终落盘的 dict",
            "DEFAULT_CONFIG / DEFAULT_BUILDINGS / DEFAULT_CANTEENS：默认值常量",
        ],
        depends_on=["json", "os", "sys", "copy（标准库）"],
        notes="为兼容 PyInstaller 打包，_config_path() 在 sys.frozen 模式下从 sys.executable 同目录读取 "
              "config.json；源码模式下从本文件同目录读取。所有数值字段在 merge_with_defaults 内做边界钳制，"
              "保证传给仿真引擎的 dict 一定合法。",
    )

    add_file_section(
        doc,
        "3.3 config.json",
        purpose="配置文件示例 + 默认值。包含 8 个核心参数（service_time、sim_duration_minutes、"
                "background_rate_lunch_per_canteen、background_rate_after_per_canteen、pre_peak_minutes、"
                "pulse_spread_minutes、to_canteen_ratio、tick_sleep）以及 8 栋教学楼、6 个食堂的预设数据；"
                "另保留 3 个旧字段（arrival_rate、peak_multiplier、burst_ratio）以兼容旧版 GUI。",
        interfaces=["纯数据文件，由 config_module 读写"],
        depends_on=[],
        notes="用户在配置界面修改并点击“保存配置”后由 save_config 自动重写。",
    )

    add_file_section(
        doc,
        "3.4 requirements.txt",
        purpose="第三方依赖版本范围锁定。",
        interfaces=[
            "pandas>=2.0,<3.0",
            "numpy>=1.24,<3.0",
            "matplotlib>=3.7,<4.0",
        ],
        depends_on=[],
        notes="使用方式：pip install -r requirements.txt。Tkinter 为 Python 标准库自带，无需安装。",
    )

    add_file_section(
        doc,
        "3.5 gui/__init__.py",
        purpose="包标识，使 gui 成为可被 import 的 Python 包。",
        interfaces=["（空文件）"],
        depends_on=[],
        notes="未来如需在包级别暴露 API，可在此文件统一 re-export。",
    )

    add_file_section(
        doc,
        "3.6 gui/main_window.py",
        purpose="主窗口 MainWindow 的实现，作为整个 GUI 的根。"
                "负责：色板与字体定义、ttk 风格配置、三 tab（参数配置 / 仿真运行 / 结果分析）切换框架、"
                "Header 仪表盘、Neumorphism 卡片基础组件 _make_card、可滚动容器 _make_scrollable、"
                "Windows 11 圆角窗口适配、应用关闭时的安全退出。",
        interfaces=[
            "class MainWindow(tk.Tk, ConfigMixin, SimMixin, ResultMixin, AnimationMixin)",
            "self.colors / self.font_*：全局视觉常量",
            "_make_card(parent, title, subtitle) -> (wrapper, body)：Neumorphism 卡片",
            "_setup_styles()：ttk Accent / Soft / Danger 按钮样式定义",
        ],
        depends_on=["tkinter", "ConfigMixin / SimMixin / ResultMixin / AnimationMixin（mixin）",
                    "config_module.load_config", "队友的 simulation_engine 与 analysis_module"],
        notes="整体风格采用新拟物主义（Neumorphism）+ Flat 设计：bg #E8ECF1 / accent #3B82F6 / "
              "shadow #C7CDD6，卡片使用三层嵌套的“深阴影 + 浅高光 + 白卡”结构模拟 3D 浮起感。",
    )

    add_file_section(
        doc,
        "3.7 gui/widgets.py",
        purpose="自定义基础控件库。包含 ScrollableFrame（滚动容器）和 SegmentedControl（Apple 风格三段切换控件）。",
        interfaces=[
            "class ScrollableFrame(tk.Frame)：带原生滚轮支持的可滚动容器",
            "class SegmentedControl(tk.Canvas)：基于 Canvas 绘制的 pill 切换控件",
        ],
        depends_on=["tkinter"],
        notes="SegmentedControl 替代 ttk.Notebook，提供更好的视觉一致性与点击区域。",
    )

    add_file_section(
        doc,
        "3.8 gui/_config_mixin.py",
        purpose="配置界面 ConfigMixin 的实现。包含：8 个核心参数输入框、教学楼/食堂可编辑表格、"
                "3 个快捷预设按钮、配置概览实时刷新、双击单元就地编辑、表格行新增/删除/恢复默认。",
        interfaces=[
            "class ConfigMixin",
            "_build_config_page(): 构建整个配置 tab",
            "save_config_action() / restore_defaults() / refresh_config_overview()：用户动作回调",
            "_collect_config_from_ui(save_to_disk=True) -> dict：从 UI 收集并校验配置",
        ],
        depends_on=["tkinter", "config_module.build_default_config / save_config"],
        notes="所有数值输入在保存时再次走 merge_with_defaults 做钳制，构成第二层防线。",
    )

    add_file_section(
        doc,
        "3.9 gui/_animation_mixin.py",
        purpose="动画与过渡效果 AnimationMixin 的实现。包含：进度条平滑动画、状态指示点呼吸效果、"
                "Header 仪表盘装饰球体浮动动画、窗口启动时的渐入效果。",
        interfaces=[
            "class AnimationMixin",
            "_animate_progress_to(target: float)：进度条平滑动画到目标值",
            "_animate_status_dot() / _animate_header_bubbles() / _fade_in_window()",
        ],
        depends_on=["tkinter", "math"],
        notes="所有动画基于 self.after() 调度，不阻塞主线程。",
    )

    add_file_section(
        doc,
        "3.10 gui/config_window.py",
        purpose="旧版 ConfigWindow 兼容别名。仅 import MainWindow 并 alias 为 ConfigWindow，"
                "保证早期外部代码（from gui.config_window import ConfigWindow）不会断裂。",
        interfaces=["class ConfigWindow(MainWindow)"],
        depends_on=["gui.main_window.MainWindow"],
        notes="本文件可在未来主仓库稳定后删除，目前保留以备其他同学的实验脚本调用。",
    )

    # 四、其他文件说明
    add_heading(doc, "四、其他文件说明", level=1)
    add_para(doc, "【README.txt】简短的中文说明，列出本包的目录结构和运行方式。打开包后第一时间阅读。")
    add_para(doc, "【源代码说明文档.docx】即本文件，详细解释每个文件、子目录、依赖与对外接口。")

    # 五、依赖关系总览
    add_heading(doc, "五、依赖关系总览", level=1)
    add_para(doc, "依赖图（→ 表示“依赖”）：")
    add_para(doc, "main.py  →  gui/main_window.py  →  config_module.py  →  config.json", indent_chars=2)
    add_para(doc, "                      ↘  gui/_config_mixin.py", indent_chars=2)
    add_para(doc, "                      ↘  gui/_animation_mixin.py", indent_chars=2)
    add_para(doc, "                      ↘  gui/widgets.py", indent_chars=2)
    add_para(doc, "                      ↘  队友的 simulation_engine.py / analysis_module.py（联调时引入）", indent_chars=2)

    # 六、运行与验证
    add_heading(doc, "六、如何运行与自验证", level=1)
    add_para(doc, "1) 安装依赖：pip install -r requirements.txt")
    add_para(doc, "2) 启动程序（需要在完整交付包中，含队友的 simulation_engine.py / analysis_module.py 等文件）："
                  "python main.py")
    add_para(doc, "3) 单元测试用例及结果详见 同级目录下的"
                  "《软件综合实训_24281098_胡哲祺_单元测试报告》.docx。")

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("胡哲祺   24281098")
    set_run_font(r, "宋体", 11, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run("2026 年 4 月 27 日")
    set_run_font(r, "宋体", 11)

    out_path = DELIVERABLE / "源代码说明文档.docx"
    doc.save(out_path)
    print(f"  wrote: 源代码说明文档.docx")


# ── 入口 ─────────────────────────────────────────────────────────────────


def main():
    print(f"==> 重建交付目录：{DELIVERABLE.name}")
    copy_files()
    write_readme()
    write_doc()
    print()
    print(f"完成！请把目录 \"{DELIVERABLE.name}\" 整体右键 → 添加到压缩文件 → 选择 RAR 格式，")
    print(f"压缩文件名建议为：{DELIVERABLE.name}.rar")


if __name__ == "__main__":
    main()
