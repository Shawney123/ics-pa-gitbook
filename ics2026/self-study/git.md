# Git 入门

Git 用提交保存工程快照，用分支记录不同的推进路线。先理解工作区、暂存区和提交，再在实验中保存每个可解释的改动。

## 配置身份

在工程根目录配置当前仓库使用的昵称和邮箱：

```bash
git config user.name "你的昵称"
git config user.email "你的邮箱"
git status
git log --oneline --decorate -10
```

## 保存改动

编辑文件后，先检查差异，再选择需要保存的文件：

```bash
git diff
git add notes/pa0.md
git diff --cached
git commit -m "Record PA0 notes"
```

提交说明应能解释做了什么、为什么。不要把口令、访问令牌或无关生成文件加入仓库。提交保存在本地，执行 `git push` 才会上传。

## 分支与阶段

从当前进度创建实验分支：

```bash
git switch -c pa1
git branch
git log --oneline --graph --decorate --all
```

完成 PA1 后，可从当前进度创建 `pa2`，也可继续在同一分支工作。切换已有分支使用 `git switch 分支名`，操作前先检查 `git status`。

## 阅读旧版本

```bash
git show 提交号:文件路径
git diff 提交号1 提交号2 -- 文件路径
```

需要实际运行旧版本时，先保存当前工作，再使用 `git switch --detach 提交号`。若要在该版本继续修改，先执行 `git switch -c 新分支名`，使后续提交有明确分支归属。

## 撤销之前先检查

`git restore --staged 文件` 只取消暂存，保留工作区内容。`git restore 文件` 会丢弃该文件未提交的修改，使用前先查看差异并保存需要的内容。不要用强制覆盖分支或清空工作区的命令来解决不了解的问题。

## 定位回归

用 `git log` 找到可能相关的提交，用 `git show` 检查改动。若已知一个正常版本和一个异常版本，可以学习 `git bisect` 二分定位；判断标准应是一条可以重复执行的测试。
