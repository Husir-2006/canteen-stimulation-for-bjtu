"""
北京交通大学就餐仿真系统
软件综合实训项目 - 小组04
版本: 1.0
"""

import sys
from gui.config_window import ConfigWindow

def main():
    print("=" * 60)
    print("   北京交通大学就餐仿真系统 v1.0")
    print("   软件综合实训课程项目 - 小组04")
    print("=" * 60)
    print("系统启动中...\n")

    try:
        # 启动主配置界面
        app = ConfigWindow()
        app.mainloop()
    except Exception as e:
        print(f"❌ 系统启动失败: {e}")
        input("按任意键退出...")
        sys.exit(1)

if __name__ == "__main__":
    main()