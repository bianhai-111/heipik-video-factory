---
name: cloud-render-burst
description: 零本机内存占用云端突发渲染器（v3.0 新增）：利用 Google Cloud 等免费赠金（如 $300 新手额度）按秒租用 8核32GB 云机运行 Remotion 渲染，增量 rsync 仅传变动文件，渲完即自动关机 + 15 分钟空闲 systemd 看门狗兜底（闲置 $0 计费），彻底解放 16GB 笔记本！
---

# 模块 08：零本机内存云端突发渲染器（8核32GB · 渲完自动关机 · v3.0 新增）

## 解决什么痛点？
16GB 笔记本同时开 AI 编辑器 + 浏览器 + Remotion 多线程渲染极易爆内存卡死。如果把重渲染剥离到按秒计费的云端突发机（如 Google Cloud `$300` 免费赠金开通 1 台 `c2d-standard-8` 8 vCPU / 32 GB RAM）：
- **本机 0 内存 / 0 CPU 占用**：渲 3 分钟 1080p 视频时本机丝滑干别的事；
- **极省流量增量同步**：`rsync` 跳过 `node_modules` 并对已压缩音视频启用增量传输，改几行 TSX 重渲只传几 KB；
- **双重防漏费死锁（闲置费用 = `$0`）**：
  1. **任务结束立刻自动关机**：通过云端引用计数锁判断无其他并行渲染任务时，下载完成片并 `ffprobe` 校验通过后立即执行 `gcloud compute instances stop`；
  2. **15 分钟空闲 `systemd` 看门狗兜底**：即使本地意外断网或强杀终端，云机检测到 15 分钟无渲染进程/高负载也会自动 `poweroff`！

## 核心文件
- `scripts/setup_cloud_render_vm.sh`：在云端 Ubuntu 24.04 VM 一键装齐 Node 24、FFmpeg、Chromium 渲染依赖、中英文字体（含 `PingFang SC → Noto Sans CJK SC` 字体无缝映射）与 15 分钟空闲自动关机 `systemd` 看门狗。
- `scripts/cloud_render_generic.py`：全环境变量驱动的通用云渲染客户端（支持整片渲染、局部帧段渲染、单帧封面渲染、`status`/`stop` 电源管理）。

## 3 步部署与用法
```bash
# 1. 在你的云账号创建 1 台 Ubuntu 24.04 8核32GB VM，并上传运行一次初始化脚本：
gcloud compute scp scripts/setup_cloud_render_vm.sh YOUR_VM_NAME:/tmp/ --zone=YOUR_ZONE
gcloud compute ssh YOUR_VM_NAME --zone=YOUR_ZONE --command="bash /tmp/setup_cloud_render_vm.sh"

# 2. 在本地终端配置你自己的环境变量（严禁把项目 ID 写死进代码仓库！）
export GCP_PROJECT_ID="your-gcp-project-id"
export GCP_ZONE="asia-east1-b"
export GCP_VM_NAME="your-render-vm"
export GCP_SSH_USER="$USER"

# 3. 一键自动开机 -> 增量同步 -> 云端 8 核渲染 -> 拉回校验 -> 自动关机！
python3 scripts/cloud_render_generic.py render \
  --project ./motion-engine \
  --comp MyVideo \
  --out ./output/final.mp4

# 仅渲前 20 秒样片（0-600 帧）或单帧静态图：
python3 scripts/cloud_render_generic.py render --project ./motion-engine --comp MyVideo --out ./output/preview.mp4 --frames 0-600
python3 scripts/cloud_render_generic.py render --project ./motion-engine --comp MyCover --out ./output/cover.png --still

# 随时查询状态或手动关机：
python3 scripts/cloud_render_generic.py status
python3 scripts/cloud_render_generic.py stop
```
