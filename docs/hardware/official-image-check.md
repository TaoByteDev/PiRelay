# 官网 Pi5 官方镜像包只读核查记录

- 核查时间：2026-12-21 21:38（Asia/Shanghai, UTC+8）
- 核查目的：确认官网下载的 Pi5 官方系统镜像包能否解压、压缩流是否完整，为后续与 `p2-verified.img` 只读对照做准备。
- 性质：只读核查。本次未重新修复文件系统、未重写镜像、未以可写方式挂载 ext4、未触碰实体 SD 卡。

## 1. 工具与环境

| 项 | 值 |
| --- | --- |
| 宿主系统 | Windows（client:582478:942742670153548） |
| 解压工具 | bsdtar 3.8.9 / libarchive 3.8.9 |
| 校验工具 | Python 3.13.14（宿主）stdlib zlib / zipfile |

## 2. 被核查包

### 2.1 Pi5 官方镜像（对照目标）

- 路径：`D:\Raspbot\Raspbot_Pi5_20240822.zip`
- 磁盘大小：9,402,168,593 字节
- 中央目录记录未压缩大小：23,089,643,520 字节
- 中央目录记录压缩大小：9,402,168,295 字节
- CRC32：`0x0E1E96C6`；压缩方法 deflate(8)；flag=0
- local header 数据流起始偏移：74

解压结果：

- bsdtar：`ZIP decompression failed (-3): Unknown error`，并报 `Error exit delayed from previous errors`。
- Python zlib：`Error -3 while decompressing data: invalid block type`。
- 逐块定位：deflate 流起点即失败，`compressed_offset=74`，`plain_bytes=0`，`invalid stored block lengths`。
- CRC 未通过验证（`crc_verified=false`）。

**结论：尚无证据** 该包可解压。两个独立工具均无法通过压缩流。

### 2.2 树莓派 4B 镜像（对照，与本机 Pi5 无关）

- 路径：`D:\Raspbot\Raspbot_20220401.zip`
- 磁盘大小：6,311,632,099 字节；中央目录未压缩大小：15,634,268,160 字节；CRC32 `0x6052024B`
- Python zlib：`Error -3 while decompressing data: invalid code lengths set`。

**结论：尚无证据** 该包可解压。

## 3. 已写出的残缺镜像（不可信）

- 路径：`D:\Raspbot\official\Raspbot_Pi5_20240822.img`
- 磁盘大小：23,089,643,520 字节（与中央目录记录的未压缩大小相等）
- 说明：该文件由损坏压缩流写出，**内容完整性未验证**，不得作为对照基准，也不得作为恢复镜像使用。

## 4. 对照样本（小课程包）

| 包 | 条目数 | testzip 结果 |
| --- | --- | --- |
| `2.硬件控制课程.zip` | 73 | 通过（无损坏条目） |
| `fix_wifi_connect.zip` | 4 | 通过 |
| `1.Opencv课程.zip` | 6,285 | 通过 |
| `3.AI视觉课程.zip` | 489 | 通过 |

小课程包完整性：**已有证据支持**（testzip 通过）。损坏现象集中在两个大镜像包。

## 5. 未完成下载残留（未处理）

- `Raspbot_Pi5_20240822 (1).zip.motrix` 113,410,048 字节
- `Raspbot_20220401 (1).zip.motrix` 308,477,952 字节
- `1.Opencv课程 (1).zip.motrix` 12,582,912 字节

## 6. 结论分级

| 事项 | 分级 |
| --- | --- |
| Pi5 官方包是否可解压 | 尚无证据 |
| 残缺 img 内容完整性 | 尚无证据（未验证） |
| 小课程包完整性 | 已有证据支持 |
| 损坏根本原因 | 尚无证据（下载链路 / 磁盘字节损坏 / 源端问题未区分；官网源未被证实损坏） |

未发现新旧记录被覆盖；损坏现象原样保留。

## 7. 安全红线执行情况

- 未访问实体 SD 卡。
- 未修改、删除、覆盖原始 raw、pristine、verified 镜像。
- 未运行 `e2fsck -y/-fy`、`fsck` 修复模式。
- 未以可写方式挂载 ext4。
- 未向 GitHub 提交镜像、私钥、密码或 APPID。

## 8. 后续步骤

1. 取得可用母版：公开渠道无直链（见第 9 节），母版在私人网盘；需先完成 CLI OAuth 授权，再经分享链接转存下载（见第 12 节）。
2. 下载完成后先跑 `zipfile.testzip` 或流式 CRC 校验，通过后再解压。
3. 现有残缺 img 与原始 zip 暂不删除，待新包校验通过后再决定清理。
4. 第二张 SD 卡真机启动验证仍处于挂起状态（无第二张卡），与本次核查无关。

## 9. 官方镜像获取渠道排查（2026-12-21 深夜复核）

在解压受阻后，对公开可访问的渠道做了只读排查，目的是判断能否在不登录、不碰实体卡的前提下重新取得可用的 Pi5 母版。

| 渠道 | 排查结果 | 分级 |
| --- | --- | --- |
| 下载页 `https://www.yahboom.com/download_app` | 仅提供遥控 APP（apk），无系统镜像 | 已有证据支持（无镜像） |
| 课程站 Raspbot / RASPBOT-V2 / raspberry5 页面 | 内容经后端 `https://api.yahboom.com/api/product-content?cname=<slug>` 返回 | 已有证据支持 |
| 后端 product-content（遍历站点 slug） | admin 直链仅有工具与源码库：WinSCP、烧录工具、VNC、协议 xlsx、`py_install.zip`；**无 admin 直链的系统母版 `.img`/大 `.zip`** | 已有证据支持（母版不在公开后端） |
| admin 目录 `https://admin.yahboom.com/public/download/` | 禁列目录：存在目录返回 403，不存在 404，已知文件 200；按 Pi5/raspberry5/Pi5 等命名批量猜测目录均 404 | 部分证据支持（目录名未枚举全） |
| 百度网盘分享（`pan.baidu.com/s/1hN5RuNGb0dcGSQMqMtelwA`，程序源码汇总） | 此前浏览器匿名会话仅见到「程序源码汇总.zip」844.5M（2025-12-31），未见 21.5G 系统镜像；本轮 web_fetch 被合规拦截，未能复核清单；下载需登录，网盘连接器未授权 | 尚无证据（登录后文件清单未核） |
| 本地下载记录（Motrix aria2.db / motrix.db、Edge 历史副本、Chrome 历史） | 无 yahboom/admin 镜像直链；Edge 仅 study/build 页面记录 | 已有证据支持（本地无直链留存） |
| 旧版 build 页 5190 网盘「出厂镜像」 | 内为 4B 旧镜像 `Raspbot_20220125.zip`，与本机 Pi5 无关 | 已有证据支持（非 Pi5） |

**复核结论（2026-12-21 21:5x）：** 公开渠道未取得可直链下载的 Pi5 系统母版；后端与 admin 复测均 200 可达，排除站点整体不可用。当前阻塞点是「缺少可用的、CRC 通过的 Pi5 官方镜像文件」，不是备份原件损坏。

### 9.1 本轮实测复核（2026-12-21 深夜，只读 HEAD / GET）

| 探测项 | 实测结果 | 分级 |
| --- | --- | --- |
| `download_version/id/16023041651093`、`id/16023041531095` | 均返回 3277 字节 SPA 外壳 HTML（`app-F7llgnA0.js`），文件直链由前端异步拉取，页面本身不内嵌镜像地址 | 已有证据支持 |
| `app-F7llgnA0.js`（711,511 字符） | 接口基址 `https://api.yahboom.com`；片段含 `/api/products`、`/api/product-search`、`product/raspberry5` 等；未发现系统母版 `.img`/大 `.zip` 直链 | 已有证据支持 |
| admin 目录存在性（12 个候选名 HEAD） | 仅 `Raspbot_V2`、`树莓派5B` 返回 403（存在但禁列目录）；其余 10 个 404 | 部分证据支持（目录名未穷尽） |
| admin 文件层（2 目录 × 10 候选名 HEAD） | 仅 `Raspbot_V2/py_install.zip` 200（39,957 字节，application/zip）；树莓派5B 目录下候选镜像名全 404 | 部分证据支持 |
| 后端 product-content（raspberry5 / Raspbot / raspbot / RASPBOT-V2） | raspberry5 320 条直链均为工具/3D 模型；Raspbot/raspbot 75 条全是 `build.html` 教程页；RASPBOT-V2 唯一外部链接为百度网盘分享；无 admin 母版直链 | 已有证据支持 |
| 百度网盘分享 `1hN5RuNGb0dcGSQMqMtelwA` | 链接被合规拦截，匿名无法列出文件清单；下载需登录，网盘连接器未授权 | 尚无证据（登录后清单未核） |
| `download_version/id/16023039721089`（烧录工具）等 3 个 id | 不跟随重定向抓取：全部返回 3277 字节统一 SPA 外壳（text/html），无 `Location` 服务端跳转；前端 DownloadVersion chunk 也不请求后端，仅 `location.replace` 回原 URL | 已有证据支持（该路由不在静态响应里给文件直链） |
| build 页 5190「树莓派系统镜像的下载和烧写」 | 教程截图网盘附件目录「附件 > 出厂镜像」下唯一文件为 `Raspbot_20220125.zip`（2022-01-26 17:31，zip），属 4B Raspbian 旧镜像，非本机 Pi5 母版 | 已有证据支持（非 Pi5） |

### 9.2 阻塞前提说明

- 本机 `p2-verified.img` 等备份原件哈希已全量复核，与归档清单一致（见第 11 节），未被本轮改动。
- 残缺 `Raspbot_Pi5_20240822.img` 内容完整性未验证，**不得**作为对照基准或恢复镜像。
- 母版日期 20240822，与用户卡内核（车端记录 `6.6.31+rpt-rpi-2712`，Debian 12.6 bookworm，aarch64）是否一致尚未核对。

### 9.3 私人网盘登录清单复核（2026-12-22 凌晨，只读）

通过已授权网盘 MCP 登录私人网盘，逐层只读列目录。未下载、未转存、未删除任何网盘文件。

| 项 | 实测结果 | 分级 |
| --- | --- | --- |
| 私人网盘 Pi5 母版 | 存在 `Raspbot_Pi5_20240822.zip`，远端路径 `/我的资源/Raspbot 视觉基础小车/附件/出厂镜像/树莓派5镜像/`，远端大小 9,402,168,593 字节 | 已有证据支持（MCP 列目录实测） |
| 私人网盘 4B 镜像 | 存在 `Raspbot_20220401.zip`，路径 `…/出厂镜像/树莓派4B镜像/`，大小 6,311,632,099 字节（4B 版本，与本机 Pi5 无关） | 已有证据支持 |
| 本地坏包与网盘大小 | 本地 `D:\Raspbot\Raspbot_Pi5_20240822.zip` 磁盘大小 9,402,168,593 字节，与远端大小一致；4B 包大小亦一致 | 已有证据支持（大小一致） |
| 网盘母版内容是否完好 | 网盘返回的 md5 字段含非十六进制字符（i/r），非标准 MD5/CRC，无法与本地哈希对拍；未下载校验 | 尚无证据 |
| 本地坏包与网盘源是否逐字节一致 | 大小一致，但缺少标准哈希/CRC 对拍；源端坏 vs 下载链路坏未区分 | 尚无证据 |

**下载阻塞点（2026-12-22 晚复核）：**

- 网盘 MCP 工具目录不含「下载到本地」的操作；`file_download` 仅生成下载指令草稿，真正下载仍要本机 CLI，且 remote 限 `/apps/bdpan/` 应用数据目录，私人 `/我的资源` 目录不支持直下。
- `bdpan` CLI 3.9.0 已装入 WSL `Ubuntu-24.04`（详见第 12 节），当前**未登录**：`whoami` 返回 `authenticated=false`、`has_valid_token=false`。
- CLI 登录走 OAuth 授权流程，授权页落到扫码登录 / 账号 / 短信登录；本轮无人值守环境下无法完成授权（无账号密码、无短信验证码、无人扫码），凭据未写入。
- 本机网盘客户端 GUI 已安装并已登录，但 GUI 自动化未获点名，未启动主程序。

## 10. 当前阻塞与待办（未完成事项）

| 编号 | 事项 | 状态 |
| --- | --- | --- |
| O1 | 取得 CRC/testzip 通过的 Pi5 官方镜像 | 阻塞：私人网盘已定位到 `Raspbot_Pi5_20240822.zip`（9,402,168,593 字节），但下载通道阻塞（MCP 无下载能力；CLI 已装 WSL 但未登录，OAuth 授权无人值守无法完成；私人目录 CLI 不支持直下；GUI 未点名） |
| O2 | 母版与 `p2-verified.img` 只读对照：内核版本、dpkg 清单、原厂程序、145 孤儿 inode 路径归属 | 阻塞于 O1 |
| O3 | 损坏成因区分（下载链路 / 磁盘字节 / 源端） | 尚无证据，未区分；本地坏包大小与网盘一致，缺标准哈希对拍 |
| O4 | 第二张 SD 卡真机启动验证 | 挂起：无第二张卡 |

## 11. 备份原件哈希复核（本轮只读自查）

复核时间：2026-12-21 深夜。算法 SHA256，全部与 `verified-manifest.json` / `pristine-manifest.json` 记录一致。

| 文件 | 字节数 | 与清单一致 |
| --- | --- | --- |
| `verified\p2-verified.img` | 22,548,578,304 | 是 |
| `verified\p1-verified.img` | 536,870,912 | 是 |
| `pristine\p2-pristine.img` | 22,548,578,304 | 是 |
| `pristine\p1-pristine.img` | 536,870,912 | 是 |
| `pristine\mbr.bin` | 512 | 是 |

## 12. CLI 安装与 OAuth 阻塞现状（2026-12-22 晚实测）

### 12.1 环境与版本

| 项 | 实测值 |
| --- | --- |
| 运行环境 | WSL `Ubuntu-24.04`（WSL VERSION 2），按需启动 |
| CLI 二进制 | `/root/.local/bin/bdpan`，17,678,520 字节 |
| CLI 版本 | `bdpan 3.9.0`，Git Commit `705560b`，Build Time `2026-11-25T11:07:51+08:00` |
| 配置路径 | `/root/.config/bdpan/config.json`（430 字节；按安全约束不读取、不输出凭据内容） |
| 平台支持 | CLI 官方支持 macOS / Linux / Windows(WSL) amd64+arm64；Windows 原生暂不支持 |

### 12.2 登录态实测

`whoami --json` 返回：

- `authenticated: false`
- `has_valid_token: false`
- `expires_at: 0001-01-01T00:00:00Z`
- `vip_type: null`、`is_svip: null`、`entitlement_status: unknown`

### 12.3 授权卡点

- 登录必须经 Skill 登录脚本（`login.sh`），禁止直接调用旧版登录子命令。
- 以 `--confirmed` 发起后，CLI 返回 `authorization_required`，给出 OAuth 授权链接；回调地址 `localhost:8902`，`response_type=cli`；CLI 不等待网页、不轮询，网页授权后下一条业务命令单次领取凭据。
- 在内置浏览器打开授权链接，页面跳转到百度账号登录页，提供扫码登录 / 账号登录 / 短信登录三种方式。
- 本轮为无人值守环境：无百度账号密码、无短信验证码、无人完成扫码；OAuth 授权无法在不打扰用户的前提下完成，**凭据未写入**。

### 12.4 下载通道约束（已核实）

- MCP 工具集无「下载到本地」操作；`file_download` 仅校验参数并生成下载指令草稿，真正下载仍由本机 CLI 执行。
- CLI `download` 的 remote 只接受 `/apps/bdpan/` 应用数据目录路径；私人 `/我的资源` 目录被路径校验拒绝。
- 私人目录文件的可行路径：先对私人母版生成分享链接，CLI 下载时先转存到 `/apps/bdpan/{日期}/`，再下载到本地；该路径同样要求 CLI 已登录。
- 母版 9.4GB，解压后镜像约 23GB；D 盘实测剩余约 45GB（已用 93%）。旧坏包 9.4GB 与残缺 img 23GB 暂不删除，待新包校验通过后再决定清理。

### 12.5 待办（解除阻塞所需）

1. 用户在浏览器完成 CLI OAuth 授权（扫码 / 账号 / 短信任一方式）。
2. 授权生效后核对 `whoami` 为已登录，再走「分享链接 → 转存 → 下载」取得母版。
3. 母版下载完成先跑 `zipfile.testzip` / 流式 CRC，通过后再解压；对照步骤见 `official-image-baseline.md` 第 6 节。

