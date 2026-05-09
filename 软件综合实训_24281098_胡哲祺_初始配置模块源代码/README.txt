软件综合实训 - 胡哲祺 (24281098) - 初始配置模块源代码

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
