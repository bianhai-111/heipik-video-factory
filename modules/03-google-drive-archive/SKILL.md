---
name: google-drive-archive
description: Google One（Pro 5TB / Ultra 20–30TB）72小时自动归档与硬盘清理工具。成片桌面留存 72h 分发后自动分类上云、逐字节校验并仅留 0.3 KB .webloc 双击秒开。
---

# 模块 03：Google Drive 72h 自动归档 + 0.3KB 清硬盘

## 适用场景
- 做视频时本地素材与成片动辄几十 GB，Mac 硬盘极易爆满；
- 充分利用 Google AI 会员自带的 **5 TB（Pro）至 20–30 TB（Ultra）** Google One 云盘空间：
  1. 成片交付桌面先留 **72 小时**，方便多平台手动/定时分发；
  2. 满 3 天后脚本自动按栏目上传至 Google Drive 并校验完整性；
  3. 确认云端无误后删除本地几十 MB/GB 大文件，在原位留下一个 **`0.3 KB .webloc`** 快捷方式——双击即可秒开云端原片！

## 核心文件
- `scripts/gdrive_archive_queue.py`：登记待归档目录与清理多余预览文件。
- `scripts/gdrive_archive_sync.py`：到期自动上传、校验并生成 `.webloc` 释放本地空间。

## 快速用法
```bash
# 1. 登记桌面交付目录进入 72h 归档队列
python3 scripts/gdrive_archive_queue.py register --dir "./Desktop/Video-Delivery/ep01"

# 2. 执行到期同步（建议配合系统定时任务每日运行）
python3 scripts/gdrive_archive_sync.py
```
