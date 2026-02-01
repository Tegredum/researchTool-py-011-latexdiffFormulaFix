# 011 latexdiff 公式修复

encoding: utf-8
author: Trae CN

这是一个 VS Code 扩展，用于修复 latexdiff 在数学公式中插入的 `\DIFadd` 和 `\DIFdel` 命令，确保 LaTeX 文件能够正确编译。

## 功能

- 自动检测并修复 LaTeX 文件中的数学环境
- 支持多种数学环境：`equation`、`align`、`gather`、`multline`、`\[ ... \]`、`\( ... \)`、`$$ ... $$`、`$ ... $`
- 提供 VS Code 命令和键盘快捷键
- 支持标准输入/输出，便于与其他工具集成
- 保持向后兼容，仍然支持命令行参数

## 要求

* Python 3.7+
* VS Code 1.107.0+

## 安装

1. 克隆或下载此仓库
2. 打开 VS Code，进入扩展目录
3. 运行 `npm install` 安装依赖
4. 运行 `npm run compile` 编译 TypeScript 代码
5. 按 `F5` 启动扩展开发模式

## 使用方法

### 在 VS Code 中使用

1. 打开一个 `.tex` 文件
2. 按下 `Ctrl+Shift+F` 快捷键，或
3. 在命令面板中输入 `Fix Latexdiff Formula` 并执行

### 命令行使用

```bash
# 使用文件参数
python src/fix_latexdiff.py input.tex [output.tex]

# 使用标准输入/输出
cat input.tex | python src/fix_latexdiff.py > output.tex
```

## 键盘快捷键

- `Ctrl+Shift+F`: 执行公式修复命令

## 扩展命令

- `Fix Latexdiff Formula`: 修复当前打开文件中的 latexdiff 公式

## 工作原理

1. 检测当前打开的文件
2. 提取所有数学环境
3. 修复每个数学环境中的 `\DIFadd` 和 `\DIFdel` 命令
4. 替换原文件内容
5. 显示操作结果

## 已知问题

- 修复后的公式格式可能会有轻微变化
- 对于复杂的嵌套数学环境，可能需要手动调整

## 发布说明

### 0.0.1

- 初始版本
- 支持基本的数学环境修复
- 提供 VS Code 命令和键盘快捷键
- 支持命令行使用
