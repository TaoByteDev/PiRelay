# 母版对照基线（p2-verified 已核实事实）

- 落档时间：2026-12-22（Asia/Shanghai, UTC+8）
- 用途：CRC/testzip 通过的 Pi5 官方母版到位后，按本清单逐项只读对照。本清单只记录本地备份中**已核实**的事实；母版尚未取得，相关对照结论一律保持未验证。
- 性质：只读基线整理。本轮未修复文件系统、未重写镜像、未以可写方式挂载 ext4、未触碰实体 SD 卡。

## 1. 对照样本（本地只读归档）

| 样本 | 字节数 | SHA256 |
| --- | --- | --- |
| `verified\p2-verified.img`（ext4 rootfs） | 22,548,578,304 | `7020ce907ff866ed447fcf92443fc0a1c987983d0fc7db21ebb5b98dc77a2f7e` |
| `verified\p1-verified.img`（FAT32 bootfs） | 536,870,912 | `0f4c23a520f7bf2a1670b28301b4fd33279709ee931d78d67abaff2eb4b138f1` |

> 本地完整清单（dpkg-list.txt、pip-list.txt、vendor-dir-list.txt、孤儿追踪 JSON 等）属于备份归档，不入库仓库；本清单仅记录计数、关键包、路径与哈希基线。

## 2. 系统基线（车端备份记录）

| 项 | 基线值 | 证据等级 |
| --- | --- | --- |
| 发行版 | Debian GNU/Linux 12 (bookworm)，aarch64 | 已有证据支持（`os-release.txt`） |
| 主板 | Raspberry Pi 5 Model B Rev 1.1 | 已有证据支持（`os-release.txt`） |
| 内核包 | `linux-image-6.6.31+rpt-rpi-2712` / `linux-image-6.6.31+rpt-rpi-v8`，版本 `6.6.31-1+rpt1`；配套 `linux-headers-6.6.31+rpt-*`、`linux-kbuild-6.6.31+rpt` | 已有证据支持（`dpkg-list.txt`） |
| 磁盘标识 | MBR disk identifier `0xd6b1883a`；p1 PARTUUID `d6b1883a-01`，p2 PARTUUID `d6b1883a-02` | 已有证据支持（`disk-layout.txt`、`fstab`、`cmdline.txt`） |
| 分区布局 | p1 LBA 8192 / 1,048,576 扇区 / 512M FAT32 `bootfs`；p2 LBA 1,056,768 / 44,040,192 扇区 / 21G ext4 `rootfs` | 已有证据支持（`disk-layout.txt`） |
| dpkg 条目数 | 1,955 | 已有证据支持（`dpkg-list.txt` 行数） |
| pip 条目数 | 373 | 已有证据支持（`pip-list.txt` 行数） |

## 3. 关键依赖基线

### 3.1 dpkg 侧

- OpenCV：`libopencv-*406` 全套 `4.6.0+dfsg-12`，`python3-opencv:arm64 4.6.0+dfsg-12`。
- GPIO：`pigpio 1.79-1+rpt1`、`pigpio-tools`、`pigpiod`、`libpigpio1`、`python3-pigpio 1.79-1+rpt1`；`rpi.gpio-common:arm64 0.7.1~a4-1+b4`。
- 未发现独立的 yahboom / raspbot deb 包：原厂程序以目录形式位于用户主目录，不经 dpkg 安装。

### 3.2 pip 侧（关键包）

| 包 | 版本 |
| --- | --- |
| Flask | 2.2.2 |
| numpy | 1.24.2 |
| Pillow | 9.4.0 |
| picamera2 | 0.3.19 |
| gpiozero | 2.0 |
| lgpio | 0.2.2.0 |
| rpi-lgpio | 0.4 |
| pigpio（pip 版，与 dpkg 1.79 并存） | 1.78 |
| pyserial | 3.5 |
| websocket-client | 1.7.0 |
| tensorflow | 2.16.1（含 `tensorflow-io-gcs-filesystem 0.36.0`） |

## 4. 原厂程序基线

- 程序目录：`/home/pi/Yahboom_project/Raspbot/raspbot`（`vendor-dir-list.txt`）。
- 开机自启（`rc.local`）：`cd` 到该目录后后台启动 `yb-discover.py` 与 `raspbot.pyc`。
- 目录内已记录的原厂条目（节选）：
  - 代码：`APPID.py`、`compile.py`、`HSV_Config.py`、`oled.py`、`PID.py`、`yb-discover.py`、`YB_Pcb_Car.py`、`old_start.sh`、`raspbot_start.sh`、`raspbot.pyc`。
  - 模型/资源：`123.xml`、`haarcascade_frontalface_default.xml`、`haarcascade_profileface.xml`、`object_detection/`、`ssdlite_mobilenet_v2_coco_2018_05_09/`、`simhei.ttf`、`templates/`、`data/`。
- 隐私说明：`APPID.py` 等含密钥的文件已在备份时脱敏，未将 APPID/私钥/密码写入仓库。

## 5. 145 个孤儿 inode 基线（p2-verified 追踪结果）

来源：`orphan-inode-followup.json` / `orphan-inode-followup-audit.md`（已入库）。

| 状态 | 数量 |
| --- | --- |
| 已找到且可读取（按 inode 可 dump） | 145 |
| 已找到但内容无法验证 | 145 |
| inode 存在但无目录归属 | 145 |
| 已不存在 | 0 |
| 无法判断 | 0 |

- `lost+found` 存在（inode 11，mode 40700），仅含 `.` 与 `..`，无孤儿文件被移入；3 个空闲零槽。
- 145 个 inode 修复前记录的大小、块数，与修复后逐一一致；首块指纹一致 140，5 个不符（inode 265543、286127、287812、291646、667210）。
- 内容完整性已验证：0。缺少修复前完整文件内容/哈希，**不能**由首块指纹或大小一致推出文件完整。
- 基线指纹分类：131 ELF、4 text、1 shebang、2 zeroed、7 unknown（含 1 个 Go 构建缓存对象），合计 77,576,815 字节。

## 6. 母版到位后对照步骤（全部只读）

1. 先对母版压缩包跑 `zipfile.testzip` / 流式 CRC；未通过不得解压、不得作为对照基准。
2. 解压后核对分区布局：p1 FAT32 / p2 ext4、LBA 与扇区数、PARTUUID 是否与第 2 节基线一致。
3. 只读提取母版 `/etc/os-release`、内核版本、内核包清单。
4. 导出母版 dpkg 清单与 pip 清单，与本地 1,955 / 373 条基线做 diff；记录母版多出或缺失的包。
5. 只读列出母版 `/home/pi/Yahboom_project/Raspbot/raspbot` 文件清单，与第 4 节基线比对；对可读取文件记录大小与 SHA256。
6. 在母版 ext4 内只读核对 145 个基线 inode：母版为完好出厂镜像，正常情况下这些文件应有正常目录归属；记录其实际路径、大小、指纹。母版若仍存在孤儿，原样记录矛盾，不得覆盖。
7. 核对引导文件：`cmdline.txt`、`config.txt`、`fstab` 的 PARTUUID 与挂载选项。

## 7. 对照安全边界（硬约束）

- 只使用母版解压出的独立只读副本；`p2-verified.img`、`p1-verified.img`、pristine、原始 raw 永久只读。
- 禁止 `e2fsck -y/-fy`、`fsck.fat -a` 等任何修复模式；禁止以可写方式挂载 ext4。
- 禁止访问或修改实体小车 GPIO、电机、舵机；禁止触碰实体 SD 卡。
- 禁止删除、覆盖、重命名现有备份文件；禁止把镜像、私钥、密码、APPID 提交到 GitHub。
- 证据不足的事项保持「尚无证据」，不得用「全部恢复 / 完整恢复 / 数据无损」等无证据表述。

## 8. 尚未解决的问题

- 母版本身是否完好：尚无证据（私人网盘副本无标准哈希/CRC 可对拍，未下载校验）。
- 本地坏包与网盘源是否逐字节一致：尚无证据（大小一致，缺标准哈希对拍；源端坏 vs 下载链路坏未区分）。
- 母版与 `p2-verified` 的内核/dpkg/原厂程序/孤儿路径归属对照：阻塞于母版取得，尚未开展。
- 第二张 SD 卡真机启动验证：挂起（无第二张卡）。
