---
title: "交叉编译报错排查：从 cannot find -lstdc++ 说起"
date: 2026-12-03T21:10:00+08:00
draft: false
weight: 20
tags: ["交叉编译", "ARM64", "CMake", "工具链"]
categories: ["工程复盘"]
summary: >-
  一次 ARM64 交叉编译环境问题的定位过程：从链接器报错到工具链缺包，
  以及一套可复用的排查清单。
description: "记录一次 ARM 交叉编译环境问题的定位过程，以及可复用的排查清单。"
ShowToc: true
TocOpen: false
ShowReadingTime: true
ShowCodeCopyButtons: true
---

> 工程复盘 #01 · 记录一次 ARM 交叉编译环境问题的定位过程，以及可复用的排查清单。

## 背景

在 x86_64 Ubuntu 上为 ARM64 目标板交叉编译一个 C++ 服务，`cmake` 配置阶段正常，链接阶段报错：

```text
/usr/lib/gcc-cross/aarch64-linux-gnu/11/../../../../aarch64-linux-gnu/bin/ld:
cannot find -lstdc++: No such file or directory
```

## 排查过程

### 1. 确认编译器与 sysroot

```bash
aarch64-linux-gnu-g++ -v
aarch64-linux-gnu-g++ -print-sysroot
```

输出显示 sysroot 为空，说明工具链依赖系统默认路径，而目标架构的 C++ 运行库并未安装。

### 2. 确认库文件是否存在

```bash
find / -name "libstdc++.so*" 2>/dev/null | grep aarch64
```

结果只找到 `libstdc++.so.6`，没有链接所需的 `libstdc++.so` 开发符号链接。

### 3. 安装交叉运行库

```bash
sudo apt install g++-aarch64-linux-gnu
```

安装后再次编译，链接通过。

## 根因

只安装了 `gcc-aarch64-linux-gnu`（C 编译器），没有安装 `g++-aarch64-linux-gnu`，因此缺少目标架构的 `libstdc++` 开发文件。

## 可复用排查清单

1. **先看完整报错**：区分编译期（头文件）与链接期（库）问题。
2. **确认工具链三元组**：`<arch>-linux-gnu-g++ -v`，检查 `--sysroot` 与搜索路径。
3. **检查库是否存在**：`find <sysroot> -name "libxxx.so*"`，注意 `.so` 与 `.so.6` 的区别。
4. **检查包是否装全**：C 与 C++ 工具链通常是分开的包。
5. **避免污染主系统**：优先使用厂商提供的完整工具链或容器镜像。

## 经验沉淀

- 交叉编译环境建议用 Docker 固化，把工具链、sysroot 和依赖版本写进镜像，团队内可直接复用。
- CI 中至少保留一次「全新环境从零构建」，避免隐式依赖系统已安装的库。
- 报错信息里出现的路径（如 `aarch64-linux-gnu/bin/ld`）往往直接指向缺失组件，先读路径再搜索。
