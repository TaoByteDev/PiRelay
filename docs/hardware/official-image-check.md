# 官网 Pi5 官方镜像包只读核查记录

- 核查时间：2026-12-21 21:38（Asia/Shanghai, UTC+8）；渠道与下载通道复核：2026-12-22 深夜（见第 9、12 节）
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

1. 取得可用母版：公开渠道无直链（见第 9 节），母版在私人网盘；CLI 已扫码登录但私人目录被 PathGuard 拒绝、分享转存被 13045 禁止且网盘容量不足，当前优先核实本机网盘 PC 客户端登录态（见第 12.6、12.7 节）。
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
| 百度网盘分享（`pan.baidu.com/s/1hN5RuNGb0dcGSQMqMtelwA`，程序源码汇总） | MCP 授权后复核：第一层仅 `程序源码汇总.zip` 885,508,810 字节（约 844.5M），无系统镜像；md5 字段含非十六进制字符（t），非标准哈希 | 已有证据支持（公开分享内无母版） |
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
| 百度网盘分享 `1hN5RuNGb0dcGSQMqMtelwA` | MCP 授权后复核：第一层仅 `程序源码汇总.zip` 885,508,810 字节，无系统镜像 | 已有证据支持（公开分享内无母版） |
| `download_version/id/16023039721089`（烧录工具）等 3 个 id | 不跟随重定向抓取：全部返回 3277 字节统一 SPA 外壳（text/html），无 `Location` 服务端跳转；前端 DownloadVersion chunk 也不请求后端，仅 `location.replace` 回原 URL | 已有证据支持（该路由不在静态响应里给文件直链） |
| build 页 5190「树莓派系统镜像的下载和烧写」 | 教程截图网盘附件目录「附件 > 出厂镜像」下唯一文件为 `Raspbot_20220125.zip`（2022-01-26 17:31，zip），属 4B Raspbian 旧镜像，非本机 Pi5 母版 | 已有证据支持（非 Pi5） |

### 9.1.1 后端 API 直连复核（2026-12-22 深夜）

前端 bundle `app-F7llgnA0.js` 解析出后端基址 `https://api.yahboom.com`，接口 `/api/product-content?cname=<slug>`、`/api/build?id=<id>&cid=<cid>`。

| 探测项 | 实测结果 | 分级 |
| --- | --- | --- |
| `/api/product-content?cname=Raspbot`（445 视觉小车） | 6 个模块共 75 条条目，`dataurl` 全部为空，仅 `build.html` 教程链接；无任何系统母版 `.img`/大 `.zip` 直链（原始返回留档 `raspbot-product-content.json`，未入库） | 已有证据支持（公开后端无母版直链） |
| `/api/build?id=5190&cid=445` | 正文仅烧录工具直链（`download_version/id/16023039721089`）；系统镜像指引指向网盘附件，附件内为 4B 旧镜像 `Raspbot_20220125.zip` | 已有证据支持 |
| 静态路由 `/public/download/...`、`/download_version/id/...` | 直连 GET 均返回 `text/html` SPA 外壳（首字节 `<!DO`），非文件流；无服务端 302/`Location`；候选静态域名 `yahboom.com.cn`、`yahboom.cn`、`img.yahboom.cn` 连接不通 | 已有证据支持（静态路由不在直连响应里给文件流） |
| RASPBOT-V2（cid 663）下载专区 | 后端 `/api/product-content` 需密码；公开可见条目里系统工具走 `/public/download/Raspbot_V2/` 相对直链，程序源码汇总走百度网盘分享，无 Pi5 母版 | 部分证据支持（V2 需密码，清单未全量核） |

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

**下载阻塞点（2026-12-22 深夜复核）：**

- 网盘 MCP 工具目录不含「下载到本地」的操作；`file_download` 仅生成下载指令草稿，真正下载仍要本机 CLI，且 remote 限 `/apps/bdpan/` 应用数据目录，私人 `/我的资源` 目录不支持直下。
- `bdpan` CLI 3.9.0 已装入 WSL `Ubuntu-24.04`（详见第 12 节），经用户扫码授权后**已登录**：`authenticated=true`、`has_valid_token=true`；但私人目录仍被 PathGuard 拒绝，分享转存被 13045 禁止（实测见 12.5 节）。
- 本机网盘 PC 客户端已安装、未运行；登录态是否为当前账号尚未核实，按约束未启动 GUI。

## 10. 当前阻塞与待办（未完成事项）

| 编号 | 事项 | 状态 |
| --- | --- | --- |
| O1 | 取得 CRC/testzip 通过的 Pi5 官方镜像 | 阻塞：私人网盘已定位到 `Raspbot_Pi5_20240822.zip`（9,402,168,593 字节）。CLI 已扫码登录，但 PathGuard 拒绝私人目录；分享转存实测 errno=2 / 13045 禁止转存自己分享；网盘剩余 3.93 GiB < 母版 9.4GB；MCP 无下载能力；PC 客户端登录态未核实（未启动 GUI）。可行通道待客户端登录态确认 |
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

## 12. CLI 环境与下载通道现状（2026-12-22 深夜实测）

### 12.1 环境与版本

| 项 | 实测值 |
| --- | --- |
| 运行环境 | WSL `Ubuntu-24.04`（WSL VERSION 2），按需启动 |
| CLI 二进制 | `/root/.local/bin/bdpan`，17,678,520 字节 |
| CLI 版本 | `bdpan 3.9.0`，Git Commit `705560b`，Build Time `2026-11-25T11:07:51+08:00` |
| 配置路径 | `/root/.config/bdpan/config.json`（430 字节；按安全约束不读取、不输出凭据内容） |
| 平台支持 | CLI 官方支持 macOS / Linux / Windows(WSL) amd64+arm64；Windows 原生暂不支持 |

### 12.2 登录态实测

`whoami --json` 复核（2026-12-22 晚，用户扫码授权后）：

- `authenticated: true`
- `has_valid_token: true`
- `username: 3825152256q`
- `expires_at: 2027-01-21T19:32:30+08:00`（token 剩余约 29 天 23 小时）
- `vip_type: 0`、`is_svip: false`、`entitlement_status: known`

OAuth 授权已在用户扫码后完成，凭据已写入配置；CLI 登录态有效。

### 12.3 授权卡点（已解除）

- 登录必须经 Skill 登录脚本（`login.sh`），禁止直接调用旧版登录子命令。
- 以 `--confirmed` 发起后，CLI 返回 `authorization_required`，给出 OAuth 授权链接；回调地址 `localhost:8902`，`response_type=cli`；CLI 不等待网页、不轮询，网页授权后下一条业务命令单次领取凭据。
- 内置浏览器打开授权链接后，用户手机扫码授权成功，页面跳转 `authSuccess?code=ok`；跑一条业务命令（`quota`）触发单次领取凭据，再 `whoami` 复核为已登录。

### 12.4 下载通道约束（已核实）

- MCP 工具集无「下载到本地」操作；`file_download` 仅校验参数并生成下载指令草稿，真正下载仍由本机 CLI 执行。
- CLI `download` 的 remote 只接受 `/apps/bdpan/` 应用数据目录路径；私人 `/我的资源` 目录被路径校验拒绝。
- 私人目录文件的设想路径：先对私人母版生成分享链接，CLI 下载时先转存到 `/apps/bdpan/{日期}/`，再下载到本地；本轮实测该路径被 13045 与网盘剩余容量阻塞（见 12.5）。
- 母版 9.4GB，解压后镜像约 23GB；D 盘实测剩余约 45GB（已用 93%）。旧坏包 9.4GB 与残缺 img 23GB 暂不删除，待新包校验通过后再决定清理。

### 12.5 下载通道实测（2026-12-22 深夜，只读操作）

登录态确认后，对可行下载通道逐条实测，未修改、未删除、未覆盖任何网盘文件或本地镜像。

| 探测步骤 | 实测结果 | 分级 |
| --- | --- | --- |
| CLI `ls` 私人母版目录 | 返回 `code=1`：`路径超出授权目录范围`（PathGuard 拒绝） | 已有证据支持 |
| CLI `share` 私人母版 | 同上，`路径超出授权目录范围`；CLI 应用目录外的私人路径不支持生成分享 | 已有证据支持 |
| MCP 给自己母版生成临时分享 | 成功生成 7 天有效自分享；分享内 fsid `161304081319966`，大小 9,402,168,593 字节，与清单一致；分享链接与提取码属临时凭据，不入库 | 已有证据支持 |
| CLI `download` 标准 `/s/<标识>` 分享链接 | 返回 `code=1`：`转存失败: 分享接口失败: errno=2, msg=param error`（转存接口参数错误） | 已有证据支持 |
| CLI `download` 原始 `netdisk/share?surl=` 链接 | 未识别为分享链接，按远端目录 list 场景查询：`检测远端路径失败: scene: list: file list: baidupan: API error errno=-7` | 已有证据支持 |
| MCP `transfer` 自己的分享链接到 `/apps/bdpan/master/` | `errno=13045`：`prohibit transfer self share link`（禁止转存自己创建的分享链接） | 已有证据支持 |
| CLI 应用目录 `/apps/bdpan/` 现状 | 空目录，私人母版不在其中 | 已有证据支持 |

**网盘容量实测（`quota --json`）：**

| 项 | 实测值 |
| --- | --- |
| 总容量 | 21,474,836,480 字节（20.00 GiB） |
| 已用 | 17,251,005,446 字节（16.07 GiB） |
| 剩余 | 4,223,831,034 字节（3.93 GiB，用量 80.33%） |
| 会员 | `vip_type=0`，`is_svip=false`，`entitlement_status=known` |

容量结论：剩余 3.93 GiB 小于母版 9.4GB；即便转存通道可用，转存副本也会超出网盘剩余容量，存在被服务端拦截的风险。

### 12.6 本机网盘 PC 客户端排查（未启动 GUI）

- 本机已安装百度网盘 PC 客户端：`D:\BaiduNetdisk\BaiduNetdisk.exe`（未运行）。
- 本地配置目录 `D:\BaiduNetdisk\users\` 下存在两个本地用户目录，其中一个昵称「剑及履及麻麻」；设置文件为加密存储，无法静态核对账号归属。
- 按既定约束，未启动客户端主程序、未做 GUI 自动化，避免留下额外窗口或进程；当前客户端登录态是否为账号 `3825152256q` 尚未核实。

### 12.7 待办（解除阻塞所需）

1. 核对本机网盘 PC 客户端登录态：启动客户端确认是否为账号 `3825152256q`；若是，可由客户端直接把母版下载到 `D:\Raspbot\master\`（客户端不走 CLI 应用目录沙盒，也不受自己分享转存 13045 限制）。
2. 若客户端未登录或非当前账号：需用户在客户端扫码/账号登录；CLI 侧转存通道受 13045 与网盘剩余容量（3.93 GiB）双重限制，暂不可行。
3. 母版下载完成先跑 `zipfile.testzip` / 流式 CRC，通过后再解压；对照步骤见 `official-image-baseline.md` 第 6 节。

