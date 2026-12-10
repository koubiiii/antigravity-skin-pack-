# ✦ Antigravity Hakimi Star-Orbit Suite — 星轨开机动画增强版（Windows）

为 **Google Antigravity 2.0 Desktop（Windows）** 打造的暗黑丝绒星轨美化套件，在上游星轨皮肤与表情包全家桶的基础上，深度增强了 **九层星轨魔法阵超新星开机动画**、**新版工具顶栏防遮挡适配** 与 **聊天表情包 `120×120px` 精致缩放**，开箱即用、零第三方依赖、支持 100% 逐字节无损卸载。

![Preview](docs/preview.png)

---

## 🌟 增强版核心亮点

### 1. 九层星轨魔法阵 × 超新星引爆开机动画（约 14.5s，60fps 丝滑优化）
- **由内向外逐阶展开（3 层 → 6 层 → 9 层）**：
  - 内核 3 层（金色四芒星核、内层八角阵、内环旋转铭文）→ 涟漪波纹外扩至 6 层（六芒星阵、倾斜粉紫行星轨道、中环星象刻度）→ 满阶 9 层（外环旋转星轨铭文、广域金色行星环、黄金光冕四极星芒）；
- **魔法阵超新星引爆 → 全屏梦幻星海 → 粒子汇聚实体化**：
  - 满阶星阵孕育 `2600` 颗星尘粒子后爆发全屏金色冲击波，粒子以物理阻尼放射铺满整个窗口并化作宁静星海漂浮，随后优雅汇聚成右下角同款哈基米立绘轮廓（自动支持你自定义替换的 `assets/hero`！），伴随星光扫描波由粒子淡出实体化为高清角色；
- **电影级 Neural HUD 与终幕觉醒**：
  - 四角取景框、实时星轨阶数/粒子数/同步率遥测、左下角终端打字机日志、全宽细光进度条，终幕浮现 **`GEMINI / ANTIGRAVITY`** 双层微光大标题与 **「✦ 星轨合鸣 · GEMINI 核心已觉醒启动 ✦」**；
- **零卡顿架构 & 随时跳过**：
  - 批处理色桶渲染 + 开机期间自动暂停后台 DOM 监听与底层舞台重绘，不抢 Electron 启动主线程；点击任意位置或按 **`Esc`** 可随时跳过，每个会话仅冷启动播放一次。

### 2. 星轨动态皮肤 & Antigravity 2.39+ 工具顶栏适配
- **HiDPI 双引擎动态星空**：底层丝绒夜空光晕 + 原生 DPR 锐利星尘画布、铜版画天球星图、轻摆星轨挂坠、悬浮沙漏与左下角暖光提灯睡猫；
- **工具顶栏防遮挡适配**：自动识别 Antigravity 新版聊天工具顶栏及 `antigravity-context-viewer` 等扩展顶栏（支持最高 `150px`），舞台自动贴齐顶栏下沿，不遮挡丝带与挂坠；
- **聊天表情包 `120×120px` 精致缩放**：内置针对 `hakimi-meme` / `agy-meme` 聊天贴图的缩放规则，不影响普通图片或 AI 生成大图；
- **对话文件右键增强**：右键对话中的文件路径可直接在资源管理器定位、复制绝对路径或复制文件名；
- **右上角实时开关**：`✦ 星轨皮肤 / ✧ 原版` 一键切换。

### 3. 配套表情包兼容说明
- 本仓库为 **轻量星轨皮肤 + 开机动画核心版**（体积仅 ~1.5 MB），已内置针对 `hakimi-meme` / `agy-meme` 表情包的 `120×120px` 缩放样式；
- 如需安装 310 张手绘表情包插件本体，请直接前往上游仓库 [qq13113013831-web/antigravity-hakimi-theme](https://github.com/qq13113013831-web/antigravity-hakimi-theme) 下载 `hakimi-meme/`。

---

## 🚀 快速使用（Windows）

> **环境要求**：Windows 10 / 11 + **Python 3.10+**（零外部依赖，无需 `pip install` 任何第三方包）。

### 1. 先看开机动画效果（不修改客户端）
下载并解压本仓库后，直接双击根目录的 **`预览开机动画.bat`**，即可在默认浏览器中预览完整 14.5s 九层星轨开机动画（支持反复重播）。

### 2. 一键安装星轨美化包（含开机动画 + 顶栏适配 + 表情缩放）
1. 双击根目录的 **`install.bat`**（若检测到 `Antigravity.exe` 仍在后台托盘运行，按提示关闭或按回车自动清理残留进程后继续）。
   - 脚本会自动探测常见安装目录与 Windows 注册表；
   - 若安装在自定义路径未找到，直接把 `Antigravity.exe` 或 `resources\app.asar` **拖到 `install.bat` 图标上松手**即可！
2. 重新打开 Antigravity 生效！

> 如需配套使用 `hakimi-meme` 表情包插件，可从上游仓库获取并启用，本补丁会自动对其聊天表情尺寸生效。

### 3. 命令行用法
```powershell
python hakimi_theme_patch.py preview              # 在浏览器预览开机动画
python hakimi_theme_patch.py dry-run              # 模拟安装/幂等/无损还原校验（不写磁盘）
python hakimi_theme_patch.py install [可选路径]    # 安装皮肤与开机动画
python hakimi_theme_patch.py status               # 查看当前注入状态
python hakimi_theme_patch.py uninstall [可选路径]  # 100% 逐字节无损卸载
```

---

## 🎨 自定义替换立绘（开机动画自动同步！）
将透明背景 PNG 命名为 `hero.png` 放进 `assets/`（需 `Pillow`），或直接替换 `assets/hero.webp`（并更新 `assets/manifest.json` 宽高），重新运行 `install.bat` 后，**右下角立绘与开机动画粒子汇聚实体化的角色都会同步换成你的自定义立绘**！

---

## 🧹 卸载与版本更新说明
- **100% 无损卸载**：双击 **`uninstall.bat`** 即可逐字节还原原版 `app.asar`（安装时会自动备份 `app.asar.hakimi-bak`）。
- **客户端官方更新后**：Antigravity 官方升级会覆盖 `app.asar`，只需再次双击 **`install.bat`** 即可 3 秒完整恢复。

---

## 🙏 致谢与开源许可（Credits & License）
- **上游项目**：本项目基于 [qq13113013831-web/antigravity-hakimi-theme](https://github.com/qq13113013831-web/antigravity-hakimi-theme)（MIT License）二次开发增强，感谢原作者与贡献者。
- **开机动画视觉参考**：电影级 HUD 构图、终端启动日志与粒子全息呈现灵感参考了 [TangMuLiEath/dsh-neural-startup](https://github.com/TangMuLiEath/dsh-neural-startup)。
- **许可证**：遵循原仓库 [MIT License](LICENSE)。
