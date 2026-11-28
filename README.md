# 计算机系统实验手册

在线阅读：https://shawney123.github.io/ics-pa-gitbook/

从 PA0 到 PA4，按章节获取源码、实现功能并测试。

- PA0：先克隆不含项目源码的主框架，再初始化 `nemu`、`abstract-machine`、`fceux-am`。
- 1.1 节：获取 `am-kernels`。
- 3.3 节：获取 `nanos-lite` 和 `navy-apps`。

主工程：https://github.com/Shawney123/ics-pa

## 编辑与预览

在仓库根目录执行 `python -m http.server 8000`，打开 `/ics2026/`。
环境准备等重写页面的源文件在 `ics2026/self-study/*.md`，其余实验章节保留静态 HTML。
编辑后执行 `python tools/update-self-study.py`，需要 python-markdown、python-lxml 和 Node.js。
脚本同步页面、导航和 Lunr 搜索索引。重复运行不会再次改变文件。

Pages 使用 `main` 分支根目录，保留 `.nojekyll`。页面包含 `noindex,nofollow,noarchive`，公开访问仍然可用。

## 来源与许可

原作者：Zihao Yu 及文中注明的贡献者。原始来源：https://github.com/NJU-ProjectN/ics-pa-gitbook 。
讲义采用 CC BY-NC-SA 3.0 中国大陆许可：https://creativecommons.org/licenses/by-nc-sa/3.0/cn/ 。
本仓库对准备流程、工程操作和页面编排作了调整，保留作者署名、许可、实验内容与练习。
