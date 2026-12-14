# Kovra Ridge 字体

生成一款全新的具有户外、硬朗、野性风格的英文+欧洲（部分国家）+东南亚罗马化文字字体

## 特性
- 支持 Shopify DTC 网站用到的符号；
- 支持 https://discoveryopt.eu 目前覆盖的欧洲国家语言文字；
- 适配 https://growth-hacker.discoveryopt.com/vi/ 规范中的使用场景，用于取代VI中现有的Kovra字体；

## 开源
- 开源到 https://github.com/discoveryoptics/kovra-ridge 项目；
- GitHub SSH 密钥在 `.github-keys/` 目录下，请将此目录加入 git ignore 列表；

## 设计决策（v1.0.0 定版，2026-12-13）
- 字形：方圆（superellipse n=4.2）曲线 + 斜切笔画末端 + 平顶 A + 方形点；签名细节为升部顶端的斜向“山脊切口”（ridge cut）。
- 开源字体设计独立于 VI：不受 VI 中“禁止战术/军事感”的约束，力求硬朗（用户确认，2026-12-13）。
- 字重与旧 Kovra 一致：Light 300 / Regular 400 / Medium 500 / Bold 700；数字默认等宽（tabular）。
- 度量：UPM 1000，大写高 700，x 高 520，升部 750，降部 −200；typo 950/−250（USE_TYPO_METRICS），win 值按全部字形实际范围计算，避免越南语叠加符号被裁切。
- 语言：en pl de fr nl ro it es sv da（discoveryopt.eu 语言选择器）+ vi id ms tl。
- 许可证：SIL OFL 1.1（已确认，2026-12-13；旧 Kovra 为 MIT，Kovra Ridge 不沿用）。
- 金属质感：指“战损划痕”（2026-12-13 用户澄清）。做成单独家族 Kovra Ridge Worn（Medium/Bold），主字体保持干净；镀铬渐变彩色版已按用户要求删除。 划痕规则：每个字符最多 3 道，偏纵向；另加极少量杂点（0～3 个小凹坑）（用户确定，2026-12-13）。
- 反传统直弧线（用户确定，2026-12-13）：h,n（右侧）、u,d,q（左下）、g（中左＝碗部左下角，降部钩不动）、p,a,D,P,R,e,9（右上；9 由 6 旋转而来，故在 6 碗部左下切）、b,5,6（中右＝碗部右上角），带符号变体随之；`TILTS` 以（转角, 目标曲线顶/底边高度）指定；其他字母一律正常弧线。实现为该转角用一条直线斜切（`TILT_CUT`=1.5，即全对角斜切的一半；用户 2026-12-13 要求程度降一半），见 `glyphs.py` 的 `TILTS`；绝不能移动字母顶/底，x 高度、大写高度、基线必须对齐（`scripts/check_alignment.py` 把关）。
- 数字 0：加右上到左下的斜线以区分 o（用户确定，2026-12-13）。
- o/O：内外同心正圆（字怀也是正圆）；只有英文基本字母 o/O 加细十字分划线，其他语言的 o 类字母（ó ö ô õ ơ ø º 等）一律纯圆环不加分划（用户确定，2026-12-13）。

## 版本
- v1.0.0（2026-12-13 定版）：字体版本号 `scripts/build.py` 的 `VERSION`="1.000"，git 标签 `v1.0.0`。之后的改动按语义化版本递增（字形微调 1.0.x，新增字符或功能 1.x.0），同时改 `VERSION` 并打对应标签。

## 工作流
- 所有字形由代码生成，改设计只改 `sources/kovra_ridge/*.py`，不要手改 `fonts/` 下的产物。
- 构建：`.venv/bin/python scripts/build.py`（同时生成根目录 `index.html` 字体样张），再运行 `scripts/build_worn.py` 生成 `fonts/worn/`。
- README 图片（GitHub 项目主页展示字体，含 Character set 全字符表）由 `scripts/readme_images.py` 生成到 `docs/images/*.svg`：GitHub 不允许 README 加载自定义字体，SVG 图片也不能加载网络字体，所以用 HarfBuzz 排版后把文字转成矢量轮廓路径（每个字形在 `<defs>` 定义一次，用 `<use>` 引用），v1.0.0 起取代 PNG。字形改动后要重新生成。
- 每次构建后运行 `scripts/check_coverage.py`（覆盖率门禁）和 `scripts/check_alignment.py`（水平面对齐门禁），并用 `scripts/proof.py` / `scripts/zoom.py` 出图目检。
