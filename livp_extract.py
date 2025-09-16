#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
livp-extract
~~~~~~~~~~~
从所选目录中查找并解压所有 .livp 文件到同一目录下（不删除 .livp，除非选择删除）。

每个 .livp 文件解压后，会得到图片文件和 .mov 文件，均以原 .livp 文件名命名。

使用方法：
直接运行本脚本，弹出目录选择对话框，选择需要处理的目录后开始处理，并在控制台输出进度与结果汇总。
"""

import os
import sys
import zipfile
import shutil
from typing import List, Tuple


def choose_directory() -> str:
    """弹出目录选择对话框，返回选中的目录路径；若无法弹窗或取消则回退到当前目录。"""
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        selected = filedialog.askdirectory(title="选择需要处理的目录（包含 .livp 文件）")
        root.update()
        root.destroy()
        if selected:
            return selected
    except Exception:
        pass
    print("未选择目录，默认使用当前目录: {}".format(os.getcwd()))
    return os.getcwd()


def ensure_safe_extract(zip_ref: zipfile.ZipFile, member: zipfile.ZipInfo, extract_dir: str) -> str:
    """防止 Zip Slip，返回安全的目标路径。如果不安全则抛异常。"""
    target_path = os.path.join(extract_dir, member.filename)
    normalized_path = os.path.normpath(target_path)
    if not normalized_path.startswith(os.path.abspath(extract_dir) + os.sep):
        raise RuntimeError("检测到潜在不安全的压缩内容路径: {}".format(member.filename))
    parent = os.path.dirname(normalized_path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    with zip_ref.open(member, "r") as src, open(normalized_path, "wb") as dst:
        shutil.copyfileobj(src, dst)
    return normalized_path


def unzip_livp(livp_path: str) -> Tuple[bool, str, List[str]]:
    base_dir = os.path.dirname(livp_path)
    file_name = os.path.basename(livp_path)
    stem = file_name[:-5] if file_name.lower().endswith(".livp") else file_name
    temp_dir = os.path.join(base_dir, file_name + "_files")
    outputs: List[str] = []

    try:
        with zipfile.ZipFile(livp_path) as zip_ref:
            if not os.path.isdir(temp_dir):
                os.mkdir(temp_dir)
            for member in zip_ref.infolist():
                if member.is_dir():
                    continue
                ensure_safe_extract(zip_ref, member, temp_dir)

        if not os.path.isdir(temp_dir):
            return False, "解压目录不存在", outputs

        for entry in os.listdir(temp_dir):
            src_path = os.path.join(temp_dir, entry)
            if not os.path.isfile(src_path):
                continue

            ext = os.path.splitext(entry)[1].lower()
            if ext == ".mov":
                dst = os.path.join(base_dir, stem + ".mov")
            else:
                dst = os.path.join(base_dir, stem + ext)
            try:
                shutil.copyfile(src_path, dst)
                outputs.append(dst)
            except Exception as copy_err:
                return False, "复制文件失败: {} -> {} ({})".format(src_path, dst, copy_err), outputs

        shutil.rmtree(temp_dir, ignore_errors=True)
        return True, "", outputs

    except zipfile.BadZipFile:
        return False, "坏的压缩文件（非标准 LIVP/ZIP）", outputs
    except Exception as e:
        return False, str(e), outputs


def process_directory(target_dir: str, delete_original: bool = False) -> None:
    """处理指定目录下所有 .livp 文件，输出进度与结果。

    delete_original: 若为 True，则在每个文件成功处理后删除原 .livp 文件。
    """
    all_files = [f for f in os.listdir(target_dir) if f.lower().endswith(".livp")]
    total = len(all_files)

    if total == 0:
        print("目录中未找到 .livp 文件: {}".format(target_dir))
        return

    print("将处理目录中的 .livp 文件: {}".format(target_dir))
    print("共计: {} 个文件".format(total))

    successes: List[str] = []
    failures: List[Tuple[str, str]] = []

    for idx, name in enumerate(sorted(all_files), start=1):
        livp_path = os.path.join(target_dir, name)
        print("[{:>3}/{:>3}] 正在处理: {}".format(idx, total, name))
        ok, err, outs = unzip_livp(livp_path)
        if ok:
            successes.append(name)
            if outs:
                print("  -> 输出: {}".format(", ".join(os.path.basename(p) for p in outs)))
            else:
                print("  -> 未产生输出文件（可能为空包）")
            if delete_original:
                try:
                    os.remove(livp_path)
                    print("  -> 已删除原文件: {}".format(name))
                except Exception as rm_err:
                    print("  !! 删除原文件失败: {}".format(rm_err))
        else:
            failures.append((name, err or "未知错误"))
            print("  !! 失败: {}".format(err or "未知错误"))

    print("\n处理完成。")
    print("成功: {} 个，失败: {} 个".format(len(successes), len(failures)))

    if successes:
        print("\n成功文件:")
        for s in successes:
            print("  - {}".format(s))

    if failures:
        print("\n失败文件:")
        for name, err in failures:
            print("  - {} -> {}".format(name, err))


def main() -> None:
    target_dir = choose_directory()
    target_dir = os.path.abspath(target_dir)
    if not os.path.isdir(target_dir):
        print("无效目录: {}".format(target_dir))
        sys.exit(1)
    try:
        choice = input("处理成功后是否删除原 .livp 文件？(y/N): ").strip().lower()
    except EOFError:
        choice = ""
    delete_original = choice in ("y", "yes")
    if delete_original:
        print("选择：处理成功后删除原 .livp 文件。")
    else:
        print("选择：不删除原 .livp 文件。")
    process_directory(target_dir, delete_original=delete_original)


if __name__ == '__main__':
    main()


