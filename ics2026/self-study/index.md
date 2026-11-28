# 计算机系统实验手册

从指令执行开始，逐步构造运行库、设备和操作系统，理解程序如何在计算机上运行。按章节推进，遇到实验任务时先实现、测试，再继续阅读。

## 实验路线

| 阶段 | 内容 | 源码获取 |
| --- | --- | --- |
| [PA0：开发环境](PA0.html) | 工具、终端、编辑器和工程初始化 | 先获取主框架，再逐步初始化 `nemu`、`abstract-machine`、`fceux-am` |
| [PA1：最简单的计算机](PA1.html) | 简易调试器、表达式、监视点 | [1.1 节](1.1.html)获取 `am-kernels` |
| [PA2：冯诺依曼计算机](PA2.html) | 指令执行、运行库、输入输出 | 继续使用现有项目 |
| [PA3：批处理系统](PA3.html) | 异常、自陷、加载与系统调用 | [3.3 节](3.3.html)获取 `nanos-lite` 和 `navy-apps` |
| [PA4：分时多任务](PA4.html) | 上下文、虚拟内存与调度 | 继续使用现有项目 |

首次使用从 [PA0](PA0.html) 开始；已经熟悉开发工具，可以直接阅读 [依赖与工具链](0.3.html) 和 [获取代码](0.6.html)。项目按使用位置引入，初始化命令会保留已经存在的目录。

## 常用入口

在工程根目录执行：

```bash
./lab projects       # 项目状态与首次引入章节
./lab arch           # 当前客户机架构
./lab doctor         # 检查依赖与配置
./lab stages         # 阶段地图
./lab todo pa1.debugger
```

具体命令见 [获取代码](0.6.html)。工具检查通过仅说明相应检查项通过，实验完成情况仍需按各节的功能要求验收。

## 查阅资料

- [信息框说明](0.1.html#信息框说明)

- [命令行](linux.html)、[man](man.html)、[Git](git.html)
- [如何阅读手册](1.7.html)
- [NEMU ISA 接口](nemu-isa-api.html)
- [x86 指令系统](i386-intro.html)与[执行示例](exec.html)
- [常见问题](FAQ.html)

## 官方手册

按目录和索引定位问题，结合所选 ISA 与接口声明阅读：

- x86：[Intel 80386 手册](https://css.csail.mit.edu/6.858/2013/readings/i386.pdf)。
- MIPS32：[Volume I](https://www.cs.cornell.edu/courses/cs3410/2008fa/MIPS_Vol1.pdf)、[Volume II](https://www.cs.cornell.edu/courses/cs3410/2008fa/MIPS_Vol2.pdf)、[Volume III](https://www.cs.cornell.edu/courses/cs3410/2008fa/MIPS_Vol3.pdf)。
- RISC-V：[ISA 规范](https://riscv.org/specifications/ratified/)、[ELF psABI](https://github.com/riscv-non-isa/riscv-elf-psabi-doc)。
- 通用接口：[ELF ABI](https://refspecs.linuxfoundation.org/elf/gabi41.pdf)、[C11 草案 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf)。
- 工具：[GCC](https://gcc.gnu.org/onlinedocs/)、[GDB](https://sourceware.org/gdb/current/onlinedocs/gdb/)、[GNU Make](https://www.gnu.org/software/make/manual/)。

## 许可与来源

原讲义由 Zihao Yu 及文中注明的贡献者编写，采用知识共享署名—非商业性使用—相同方式共享 3.0 中国大陆许可。此处整理了环境准备与工程操作说明，保留实验内容、作者署名和许可。原始来源及许可链接见页脚。
