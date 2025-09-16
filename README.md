## livp-extract

解压 `.livp` 文件，提取其中的封面图片与 `.mov` 视频到同一目录下。

- 支持图形界面选择处理目录（无 GUI 时回退到当前目录）
- 逐个处理并显示进度与最终汇总
- 可选在成功后删除原 `.livp`（默认不删除）
- 安全解压（防止 Zip Slip 路径穿越）

### 使用场景

iPhone 的实况照片导出时可能得到 `.livp` 文件。本工具可批量解压 `.livp`，并得到：
- 一张封面图片（扩展名依资源而定，如 `.jpg`、`.png`）
- 一个 `.mov` 视频

输出文件均以原 `.livp` 文件名命名，例如：
- `IMG_0001.livp` → `IMG_0001.jpg` 与 `IMG_0001.mov`

### 运行环境

- Python 3.7+
- 可选 GUI 支持（`tkinter`）。无 GUI 时自动回退到当前目录。

### 使用方法

在终端中运行：

```bash
# 在项目根目录运行（推荐）
python3 livp_extract.py
# 或（Windows/部分环境）
python livp_extract.py
```

- 程序会弹出“选择目录”对话框；若取消或无 GUI，则默认使用当前工作目录。
- 将询问是否在成功后删除原 `.livp`：
  - 输入 `y`/`yes` → 删除
  - 直接回车或其他输入 → 不删除（默认）

示例输出：

```
将处理目录中的 .livp 文件: /path/to/dir
共计: 12 个文件
[  1/ 12] 正在处理: IMG_0001.livp
  -> 输出: IMG_0001.jpg, IMG_0001.mov
  -> 已删除原文件: IMG_0001.livp
...
处理完成。
成功: 12 个，失败: 0 个
```

### 注意事项

- 程序不会修改 `.livp` 内容，只会解压并复制需要的文件。
- 若选择删除原文件，仅在“该文件成功处理完成”时才会删除。
- 若压缩内容不规范或损坏，会在结果中以失败项列出。
- 已包含路径安全校验，防止压缩包内文件越权写入。

### 开发说明

关键文件：
- `livp_extract.py`：主程序（目录选择、批处理、解压、安全写入、可选删除）。

主要函数：
- `choose_directory()`：选择/确定处理目录。
- `process_directory(target_dir, delete_original=False)`：批量处理 `.livp`。
- `unzip_livp(livp_path)`：解压并输出 `.mov` 与图片。

### License

MPL-2.0

---

## English (Brief)

Extract cover image and `.mov` from `.livp` files into the same directory.

- GUI directory picker (falls back to CWD)
- Progress and final summary
- Optional deletion of original `.livp` after success (default: keep)
- Zip slip safe extraction

Run:

```bash
# From project root
python3 livp_extract.py
# or (Windows/some envs)
python livp_extract.py
```

Requires Python 3.7+. Licensed under MPL-2.0.


