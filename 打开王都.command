#!/bin/bash
# 双击：用 Blender 打开王都，进入相机视角
cd "$(dirname "$0")" || exit 1
BL=""
for p in "/Applications/Blender.app" "$HOME/Applications/Blender.app" /Applications/Blender*.app; do
  [ -x "$p/Contents/MacOS/Blender" ] && BL="$p/Contents/MacOS/Blender" && break
done
if [ -z "$BL" ]; then
  echo "没有找到 Blender。请先从 https://www.blender.org/download/ 安装 5.3 或更新的版本，再双击这个文件。"
  read -r -p "按回车关闭" _; exit 1
fi
echo "正在打开，要等一两分钟。打开后按 Z 选“渲染”看成片效果；第一次渲染要先编译显卡程序，可能要十几分钟。"
"$BL" Flacier.blend --python src/open_rendered.py
