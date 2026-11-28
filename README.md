# ICS2026 个人自学讲义

在线阅读：https://Shawney123.github.io/ics2026-guide/

基于 NJU ICS2026 静态讲义，面向 Arch Linux 和个人自学。保留原教学内容及实验留白，调整源码获取顺序、ISA/clangd 环境和 Git 工作流，关闭课程作业跟踪与提交要求。

- PA0：nemu、abstract-machine、fceux-am。
- PA1 的 1.1 节：获取 am-kernels。
- PA3 的 3.3 节：获取 nanos-lite、navy-apps。

原作者：Zihao Yu 及原讲义注明的贡献者。来源：https://github.com/NJU-ProjectN/ics-pa-gitbook 。讲义沿用 CC BY-NC-SA 3.0 中国大陆：https://creativecommons.org/licenses/by-nc-sa/3.0/cn/ 。保留全部原署名；2026-11-28 的自学改编范围见 `ics2026/self-study.html`。

## 本地预览与编辑

在仓库根目录执行 `python -m http.server 8000`，打开 `/ics2026/self-study.html`。
三个重写页面的源文档在 `ics2026/self-study/*.md`，其余章节直接保留改编后的静态 HTML。
编辑后执行 `python tools/update-self-study.py`，需要 python-markdown、python-lxml 和 Node.js。
脚本更新页面导读、阶段操作说明和全站搜索索引；只影响 2026 版。

## 发布

GitHub Pages 使用 main 分支根目录，`.nojekyll` 保留现有 GitBook 静态资源。
`git push origin main` 后由 GitHub Pages 重新部署。本仓库不含其它年份或实验答案。
