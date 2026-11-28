# ICS2026 个人自学版导读

本版本以南京大学 ICS2026 讲义和官方未完成框架为基础，面向 Arch Linux 上的个人学习。改编日期：2026-11-28。保留原教学内容、思考题和实验留白，工程工具处理版本固定、依赖、架构选择和编辑器配置。

原作者为 Zihao Yu 及讲义中注明的贡献者；原讲义来源为 [NJU-ProjectN/ics-pa-gitbook](https://github.com/NJU-ProjectN/ics-pa-gitbook)。讲义继续按 [CC BY-NC-SA 3.0 中国大陆](https://creativecommons.org/licenses/by-nc-sa/3.0/cn/) 发布。本改编为个人自学版本，课程规则以原版为准。

## 从哪里开始

1. 阅读 [Arch 工具安装](0.3.html)。已有 Arch 环境时无需重新安装 Ubuntu。
2. 按 [0.6：获取代码与 Git](0.6.html) 获取 PA0 工作区、选择 ISA、配置 clangd。
3. 进入 PA1 后在 [1.1 节](1.1.html) 获取 `am-kernels`。
4. 进入 PA3 后在 [3.3 节](3.3.html) 分别获取 `nanos-lite` 和 `navy-apps`。

| 阶段 | 工作区中的项目 |
| --- | --- |
| PA0 | nemu、abstract-machine、fceux-am |
| PA1 / PA2 | 加上 am-kernels |
| PA3 / PA4 | 再加上 nanos-lite、navy-apps |

`lab`、`tools/`、`tests/`、`docs/`、`patches/` 属于宿主工程工具，可从 PA0 保留。`./lab projects` 显示当前状态。`init.sh` 只补齐不存在的目录，重复执行不会覆盖实验。Navy 的固定版本 newlib/compiler-rt 随 Navy 获取。

## 源码仓库

- [主工程：ics2026-lab](https://github.com/Shawney123/ics2026-lab)（私有，需要账号权限）
- [PA1：ics2026-am-kernels](https://github.com/Shawney123/ics2026-am-kernels)
- [PA3：ics2026-nanos-lite](https://github.com/Shawney123/ics2026-nanos-lite)
- [PA3：ics2026-navy-apps](https://github.com/Shawney123/ics2026-navy-apps)
- [本讲义：ics2026-guide](https://github.com/Shawney123/ics2026-guide)

子项目按固定 commit 和 SHA256 获取，下载后是普通源码目录，不带原课程提交历史或嵌套 `.git`。原始源码来源及许可保留在 lock、来源说明和文件头中。

## 架构与编辑器

保留 NEMU 原来的 menuconfig。可选 x86、MIPS32、RV32、RV64、LoongArch32r；工具以当前 `.config` 为准。讲义中的 ISA 示例需要结合自己选择的架构阅读。默认建议先走 RV32；MIPS32、LoongArch32r 需要另行准备客户机交叉工具链。

```bash
./lab arch
./lab menuconfig
./lab clangd
./lab projects
```

每次修改配置或获取新项目后刷新 clangd。LoongArch32r 使用 `./lab clangd --host-only`。工程检查通过不代表指令、klib、OS 或应用已完成；代码中的 TODO 和原始断言仍是练习入口。

## 个人学习记录

已经移除自动开发跟踪、身份变量、课程提交和打包入口。编译、运行、调试不会自动创建 Git 提交或上传记录。无需学号、PDF 报告、tracer 分支或空提交。可以自行手动 commit、写笔记、保留失败用例。

讲义中历史性的课程评分和 FAQ 讨论仅作为原课程背景。自学以能解释并验证自己的实现为目标；推荐亲自完成算法、思考题和调试过程。请勿把学生自己的答案推入公开的框架仓库。

## 工程与实验的边界

工程工具没有提供表达式求值、监视点、完整指令、klib、异常、系统调用、文件系统、分页或调度答案。`./lab smoke` 只检查已提供的基础设施。`./lab check` 执行公开用例或列出手工标准，失败可能正是当前尚未完成的练习。
