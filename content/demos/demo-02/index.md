---
title: "minimind_reproduce：学习复现 minimind"
date: 2026-03-18T16:18:27+08:00
draft: false
weight: 15
tags: ["LLM", "PyTorch", "minimind", "项目复现", "MoE"]
categories: ["项目"]
columns: ["minimind"]
summary: >-
  Learn to reproduce the project of minimind.
  学习如何复现 minimind 项目，配套 00_Note 学习笔记覆盖模型组件、训练与 MoE 机制。
description: "Learn to reproduce the project of minimind. 学习如何复现minimind项目。"
ShowToc: true
TocOpen: false
ShowReadingTime: true
ShowCodeCopyButtons: true
---

> 项目 #02 · 学习复现 minimind 项目。

## 项目简介

本项目的介绍取自仓库 About：

> Learn to reproduce the project of minimind. 学习如何复现minimind项目。

## 仓库信息

| 项目 | 内容 |
| --- | --- |
| 仓库地址 | [github.com/shiphex/minimind_reproduce](https://github.com/shiphex/minimind_reproduce) |
| About | Learn to reproduce the project of minimind. 学习如何复现minimind项目。 |
| 项目亮点 | 以手写代码的方式复现 minimind 的训练与推理；配套笔记覆盖环境搭建、模型结构、RMSNorm、RoPE + YaRN、GQA、FFN、MoE 等主题，并为模型组件与推理入口补充了分层测试，便于按步骤学习与验证。 |

## 学习笔记

以下笔记按主题整理，**链接直接指向仓库 `00_Note` 中的原文**，仓库更新后点击即可看到最新版本，本站不再单独维护副本：

- 完整目录：[00_Note](https://github.com/shiphex/minimind_reproduce/tree/main/00_Note)

### 环境与整体结构

- [01_环境搭建](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/01_环境搭建.md) —— 基于 uv / venv 的 Python 3.11 环境初始化与依赖安装。
- [03_模型构建](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/03_模型构建.md) —— `MinimindConfig` 参数含义与 MiniMind 整体结构图。
- [03_reffer_layer](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/03_reffer_layer.md) —— `num_hidden_layers` 与 Transformer Layer 串联堆叠的关系。

### Transformer 核心组件

- [04_RMSNorm归一化](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/04_RMSNorm归一化.md) —— 从归一化的动机讲到 RMSNorm 的实现与数值稳定性。
- [05_RoPE+YaRN](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/05_RoPE+YaRN.md) —— 旋转位置编码 RoPE 的频率设计与 YaRN 长度外推。
- [06_GQA](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/06_GQA.md) —— 从 MHA 到分组查询注意力 GQA 的头共享方式。
- [06_refer_softmax](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/06_refer_softmax.md) —— 自注意力中 softmax 为何要除以 √d_k。
- [07_FFN](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/07_FFN.md) —— 前馈网络的作用，以及 MiniMind 所用 SwiGLU 的门控结构。

### 模块组装与数据

- [08_模块封装](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/08_模块封装.md) —— 用残差视角拆解 MiniMindBlock 中 Norm、Attention 与 FFN 的组合。
- [09_refer_PretrainDataset](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/09_refer_PretrainDataset.md) —— 预训练数据集 `PretrainDataset` 两种实现范式的差异与取舍。
- [90_数据集路径与模型保存路径修改说明](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/90_数据集路径与模型保存路径修改说明.md) —— 本地复现时数据集与权重路径的配置说明。

### MoE 与训练机制

- [10_MoE_Forward](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/10_MoE_Forward.md) —— minimind-3-moe 的专家路由与前向流程。
- [10_refer_Actual_Training_Methods](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/10_refer_Actual_Training_Methods.md) —— 按专家收集 token 打包训练的 MoE 高效实现。
- [10_refer_ce_aux_loss](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/10_refer_ce_aux_loss.md) —— 序列级辅助损失（`seq_aux`）的计算与负载均衡。
- [10_refer_shared_expert](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/10_refer_shared_expert.md) —— 主流厂商对是否保留 shared expert 的不同路线与权衡。
- [10_refer_训练侧和推理侧实现逻辑](https://github.com/shiphex/minimind_reproduce/blob/main/00_Note/10_refer_训练侧和推理侧实现逻辑.md) —— 训练侧与推理侧实现逻辑的对照梳理。
