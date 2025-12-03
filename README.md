````markdown
# 🧩 Perfect Sudoku (完美数独)

> 一个基于 Python Tkinter 开发的、遵循 MVC 架构的桌面级数独游戏应用。
> 集成了唯一解生成算法、响应式 UI 设计及完整的数据持久化功能。

![Python](https://img.shields.io/badge/Python-3.12%2B-blue) ![GUI](https://img.shields.io/badge/GUI-Tkinter%2Fttk-green) ![License](https://img.shields.io/badge/License-MIT-orange)

## 📖 项目简介 (Introduction)

本项目不仅仅是一个简单的数独游戏脚本，而是一个按照软件工程标准开发的桌面应用程序。

为了解决传统开源数独项目常见的“生成多解谜题”、“UI 交互僵硬”等痛点，本项目引入了 **计数回溯算法 (Counting Backtracking)** 进行唯一性校验，并重构了基于 **Grid 权重** 的响应式布局系统，使其在不同分辨率屏幕下均有优秀表现。

## ✨ 核心功能 (Key Features)

### 🎮 游戏体验
* **多难度自适应**：提供 简单/中等/困难/专家 四级难度，算法动态调整挖空数量。
* **智能辅助系统**：
    * **实时仪表盘**：底部实时监控 1-9 每个数字的剩余待填量，完成后自动标记。
    * **智能高亮**：选中数字时，自动高亮全盘相同的数字（青色），辅助视觉搜索。
    * **即时纠错**：填入错误数字时立即以此红色警示。
* **完整游戏流**：支持 **暂停/继续**（防作弊遮挡）、无限步 **撤销 (Undo)**、**智能提示 (Hint)**。

### ⚙️ 技术亮点
* **严谨的生成算法**：在谜题生成阶段引入递归解法计数器，确保生成的每一个谜题都有且仅有唯一的逻辑解。
* **数据持久化**：内置排行榜系统，使用 JSON 文件本地存储各难度的 Top 5 最快记录。
* **高清/响应式适配**：
    * 基于 `ttk` 主题引擎（Clam）重绘界面。
    * 解决了 Tkinter 在高 DPI 屏幕下的字体模糊与过小问题。
    * 窗口支持任意拉伸、最大化，棋盘网格自动计算权重进行缩放。

## 🏗️ 技术架构 (Architecture)

本项目采用严格的 **MVC (Model-View-Controller)** 分层架构设计，实现了逻辑与界面的解耦：

| 模块 | 类名 | 职责描述 |
| :--- | :--- | :--- |
| **Model** | `SudokuBoard` | 核心业务逻辑。负责棋盘数据维护、回溯算法生成、唯一性校验、撤销栈管理。不含任何 GUI 代码。 |
| **View** | `CellWidget` | 自定义 UI 组件。继承自 `tk.Frame`，封装了单元格的复杂渲染逻辑（背景色状态机、笔记网格布局）。 |
| **Controller** | `SudokuGameApp` | 调度中心。处理用户交互（鼠标/键盘）、计时器线程、游戏状态机（暂停/结束）以及 Model 与 View 的数据同步。 |
| **Data** | `LeaderboardManager` | 数据层。负责 JSON 文件的读写与排行榜排序逻辑。 |

## 🚀 快速开始 (Getting Started)

### 方式一：直接运行 (Windows)
在 [Releases](../../releases) 页面下载最新发布的 `.exe` 文件，双击即可直接运行，无需安装 Python 环境。

### 方式二：源码运行
1. **环境要求**：Python 3.x (建议 3.10+)
2. **克隆仓库**：
   ```bash
   git clone [https://github.com/你的用户名/PerfectSudoku.git](https://github.com/你的用户名/PerfectSudoku.git)
   cd PerfectSudoku
````

3.  **运行**：
    ```bash
    # 直接运行主程序
    python main.py
    ```

## 🧪 测试 (Testing)

项目包含单元测试模块，主要针对 Model 层的核心逻辑进行验证。

```bash
# 运行单元测试
python test_sudoku.py
```

*测试覆盖范围：空盘初始化、规则冲突检测、求解器回溯能力、**生成器唯一解验证**、边界输入处理。*

## 📦 打包构建 (Build)

本项目配置了 PyInstaller 打包支持，可生成独立的 Windows 可执行文件。

```bash
# 安装 PyInstaller
pip install pyinstaller

# 执行打包命令
pyinstaller --onefile --windowed --name "完美数独" main.py
```

## 📸 截图 (Screenshots)

*(此处建议放一张游戏运行截图，展示高亮和仪表盘效果)*

-----

**Author:** [你的名字]  
**Developed with:** Python & AI Assistance

```
```