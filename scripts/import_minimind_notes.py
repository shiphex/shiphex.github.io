#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 shiphex/minimind_reproduce 仓库 00_Note 中的笔记同步成 Hugo 文章。

用法：
    git clone https://github.com/shiphex/minimind_reproduce.git external/minimind_reproduce
    python scripts/import_minimind_notes.py

可用环境变量 MINIMIND_NOTES_SRC 指定笔记仓库所在目录。
输出目录 content/notes/minimind/ 已在 .gitignore 中忽略，每次运行会整体重建，
因此主页文章始终与仓库 00_Note 保持一致。
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(os.environ.get("MINIMIND_NOTES_SRC", ROOT / "external" / "minimind_reproduce"))
NOTE_DIR = SRC / "00_Note"
OUT = ROOT / "content" / "notes" / "minimind"

REPO = "https://github.com/shiphex/minimind_reproduce"
RAW_BASE = "https://raw.githubusercontent.com/shiphex/minimind_reproduce/main/00_Note"
BLOB_BASE = f"{REPO}/blob/main/00_Note"

# 人工整理过的元信息：slug / 标题 / 标签。
META = {
    "01_环境搭建": ("env-setup", "环境搭建", ["环境搭建", "uv"]),
    "03_模型构建": ("model-build", "模型构建", ["模型结构", "Transformer"]),
    "03_reffer_layer": ("transformer-layer", "Transformer Layer 的堆叠方式", ["模型结构", "Transformer"]),
    "04_RMSNorm归一化": ("rmsnorm", "RMSNorm 归一化", ["RMSNorm", "归一化"]),
    "05_RoPE+YaRN": ("rope-yarn", "RoPE + YaRN 位置编码", ["RoPE", "YaRN", "位置编码"]),
    "06_GQA": ("gqa", "GQA 分组查询注意力", ["GQA", "Attention"]),
    "06_refer_softmax": ("softmax-scaling", "注意力中的 softmax 缩放", ["Attention", "Softmax"]),
    "07_FFN": ("ffn", "FFN 前馈网络", ["FFN", "SwiGLU"]),
    "08_模块封装": ("block", "MiniMindBlock 模块封装", ["Transformer", "残差"]),
    "09_refer_PretrainDataset": (
        "pretrain-dataset",
        "PretrainDataset 的两种实现",
        ["预训练", "数据集"],
    ),
    "10_MoE_Forward": ("moe-forward", "MoE Forward 前向流程", ["MoE", "专家路由"]),
    "10_refer_Actual_Training_Methods": (
        "moe-training",
        "MoE 按专家打包训练",
        ["MoE", "训练"],
    ),
    "10_refer_ce_aux_loss": ("aux-loss", "序列级辅助损失（seq_aux）", ["MoE", "损失函数"]),
    "10_refer_shared_expert": ("shared-expert", "是否需要 shared expert", ["MoE", "架构设计"]),
    "10_refer_训练侧和推理侧实现逻辑": (
        "train-inference",
        "训练侧与推理侧实现对照",
        ["MoE", "训练", "推理"],
    ),
    "90_数据集路径与模型保存路径修改说明": (
        "dataset-paths",
        "数据集与模型保存路径配置",
        ["数据集", "配置"],
    ),
}


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(SRC), *args], capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


def first_commit_date(rel_path: str, fallback: str) -> str:
    try:
        dates = git("log", "--diff-filter=A", "--follow", "--format=%aI", "--", rel_path).split()
    except subprocess.CalledProcessError:
        return fallback
    return dates[-1] if dates else fallback


def fallback_date() -> str:
    try:
        dates = git("log", "--reverse", "--format=%aI").split()
        if dates:
            return dates[0]
    except subprocess.CalledProcessError:
        pass
    return datetime.now().astimezone().isoformat(timespec="seconds")


def strip_leading_h1(text: str) -> str:
    lines = text.splitlines()
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    while i < len(lines) and re.match(r"^#\s+\S", lines[i]):
        i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
    return "\n".join(lines[i:]).strip()


def strip_markdown(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"[*_~>#|]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def summarize(body: str, limit: int = 110) -> str:
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if "$" in block:
            continue
        candidate = block
        if not candidate or candidate[0] in "#>|`!<":
            continue
        if candidate.startswith(("-", "*", "1.", "\\")):
            continue
        plain = strip_markdown(candidate)
        if len(plain) < 20:
            continue
        return plain if len(plain) <= limit else plain[: limit - 1].rstrip() + "…"
    return ""


def yaml_quote(value: str) -> str:
    return '"' + value.replace("\\", "").replace('"', "'") + '"'


def rewrite_images(body: str) -> str:
    def repl(match: re.Match[str]) -> str:
        return f"]({RAW_BASE}/{quote(match.group(1), safe='/')})"

    body = re.sub(r"\]\((images/[^)\s]+)\)", repl, body)
    return re.sub(
        r'src="(images/[^"]+)"',
        lambda m: f'src="{RAW_BASE}/{quote(m.group(1), safe="/")}"',
        body,
    )


def order_key(stem: str) -> tuple[int, int, str]:
    prefix = re.match(r"^(\d+)", stem)
    number = int(prefix.group(1)) if prefix else 999
    is_refer = 1 if "refer" in stem or "reffer" in stem else 0
    return number, is_refer, stem


def main() -> int:
    if not NOTE_DIR.is_dir():
        print(f"[import-notes] 未找到 {NOTE_DIR}，跳过（站点将不包含同步笔记）", file=sys.stderr)
        return 0

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    repo_date = fallback_date()
    stems = sorted(
        (p.stem for p in NOTE_DIR.glob("*.md") if p.stat().st_size > 0), key=order_key
    )

    for index, stem in enumerate(stems, start=1):
        source = NOTE_DIR / f"{stem}.md"
        text = source.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
        slug, title, tags = META.get(
            stem,
            (
                re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or f"note-{index:02d}",
                re.sub(r"^\d+_", "", stem).replace("_", " "),
                ["minimind"],
            ),
        )

        body = rewrite_images(strip_leading_h1(text))
        summary = summarize(body)
        date = first_commit_date(f"00_Note/{source.name}", repo_date)
        source_url = f"{BLOB_BASE}/{quote(source.name)}"

        front_matter = "\n".join(
            [
                "---",
                f"title: {yaml_quote(title)}",
                f"date: {date}",
                "draft: false",
                f"weight: {index * 10}",
                "tags: [" + ", ".join(yaml_quote(t) for t in tags) + "]",
                'categories: ["文章"]',
                'columns: ["minimind"]',
                f"summary: {yaml_quote(summary)}",
                f"description: {yaml_quote(summary)}",
                "math: true",
                "homeCard: false",
                "ShowToc: true",
                "TocOpen: false",
                "ShowReadingTime: true",
                "ShowCodeCopyButtons: true",
                "---",
            ]
        )
        notice = (
            f"> 本文自动同步自 [{REPO.split('/')[-1]} · 00_Note]({source_url})，"
            "仓库更新后以原文为准。\n"
        )

        (OUT / f"{slug}.md").write_text(
            f"{front_matter}\n\n{notice}\n{body}\n", encoding="utf-8"
        )
        print(f"[import-notes] {source.name} -> {slug}.md ({date})")

    print(f"[import-notes] 完成，共 {len(stems)} 篇 -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
