import tkinter as tk
from tkinter import messagebox

def main():
    root = tk.Tk()
    root.title("北京交通大学就餐仿真系统 - v1.0")
    root.geometry("800x600")
    tk.Label(root, text="就餐仿真系统启动成功！\n\n正在准备配置界面...", font=("微软雅黑", 16)).pack(pady=100)
    tk.Button(root, text="进入配置界面", command=lambda: messagebox.showinfo("提示", "配置界面开发中...")).pack()
    root.mainloop()

if __name__ == "__main__":
    main()