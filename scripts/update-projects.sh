#!/usr/bin/env bash
# 把 projects/ 下 9 个子模块更新到各自仓库 main 的最新提交，复制题图和预览图到 gallery/，再重画首页总题图。
# 用法：在仓库根目录运行 bash scripts/update-projects.sh；跑完用 git status 看改动，确认后自己提交。
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git submodule update --init --remote --depth 1
for d in projects/*/; do
  n="$(basename "$d")"
  mkdir -p "gallery/$n"
  cp "${d}docs/readme/banner-light.jpg" "${d}docs/readme/banner-dark.jpg" "gallery/$n/"
  cp "${d}"docs/readme/preview-*.jpg "gallery/$n/"
done
cp projects/17-21-taoxianju/docs/cover.jpg gallery/17-21-taoxianju/cover.jpg
# README 项目表里的提交号跟着子模块走
for d in projects/*/; do
  p="${d%/}" h="$(git -C "$d" rev-parse --short=7 HEAD)" perl -pi -e 's/(\[子模块\]\(\Q$ENV{p}\E\) `)[0-9a-f]{7}`/$1$ENV{h}`/g' README.md
done
python3 scripts/make_cover.py
git submodule status
git status --short
