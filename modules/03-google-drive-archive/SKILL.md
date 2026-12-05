---
name: google-drive-archive
description: Google One（Pro 5TB / Ultra 20–30TB）72小时自动归档与硬盘清理工具。成片桌面留存 72h 分发后自动分类上云、逐字节校验并仅留 0.3 KB .webloc 双击秒开。
---

# 模块 03：Google Drive 72h 自动归档 + 0.3KB 清硬盘（v3.0）

## 适用场景与 v3.0 修复亮点
- 做视频时本地素材与成片动辄几十 GB，Mac 硬盘极易爆满；
- 充分利用 Google AI 会员自带的 **5 TB（Pro）至 20–30 TB（Ultra）** Google One 云盘空间：
  1. **72h 样片安全留存铁律（修复误删痛点）**：制作、出正片或刚发布时**严禁提前删除 20s 样片**，正片与样片一并在本地留满 **72 小时** 供多平台分发与复查；
  2. **白名单精确上云 + 限流指数退避**：满 3 天后 `gdrive_archive_sync.py` 自动按自定义分类**只上传最终正片 + 正式封面**（内置 `rateLimitExceeded` 指数退避重试，防 Google Drive API 限流失败）并做**文件名 + 字节数 100% 校验**；
  3. **核验通过后统一释放空间**：确认云端完整无误后，再统一清理本地大视频与残留样片，在原位留下一个 **`0.3 KB .webloc`** 快捷方式——双击即可秒开云端原片！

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
