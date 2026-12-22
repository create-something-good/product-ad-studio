# Product Ad Studio

## Start in Codex

Open this repository in Codex and paste a brief like this one.

> Use $product-ad-director to make a 15-second English ad for [product URL] for Amazon US. The audience is [buyer]. Show [real use case]. I have [files or no footage]. Check access first and recommend what I need. Ask me to choose the lead and supporting benefits first. Wait for my choice before proposing concepts or writing a script.

[Check first-use access](docs/approvals.md#first-use) with `python -m studio setup new` for new shots, `python -m studio setup local` for a recut or `python -m studio setup resume` for a saved remote task. These checks run offline. The [local demo](docs/demo.mp4) and local editing need no generation account.

## Product Ad Studio 的剪辑风格

我们用实景特写讲清一个卖点。先拍使用场景，在关键动作发生时切到产品，再让观众看清结果。字幕和动效只补充画面里看不见的信息，音效跟着动作走，片尾留足时间看清品牌和型号。

## 三个 Role Skill，八个 Hook

| 角色 | 需要人工确认的环节 |
| --- | --- |
| [Product Ad Director](.agents/skills/product-ad-director/SKILL.md) | ① 根据产品页确认核心卖点　② 选择创意方向　③ 确认以实景特写为主的分镜 |
| [Video Maker](.agents/skills/video-maker/SKILL.md) | ④ 根据实景参考图生成关键帧，确认模型、用量和费用　⑤ 用选定模型生成视频，确认素材后用代码剪辑 |
| [Product Reviewer](.agents/skills/review-product-ad/SKILL.md) | ⑥ 核实产品功能和使用条件　⑦ 进行 Taste 审美审查　⑧ 逐镜检查动作、受力和物体位置是否符合物理规律 |

八个环节逐项确认。审查记录和人工确认分开保存，成片改动后重新执行第 6–8 项。

Start with a [multiple-choice question about benefits](docs/approvals.md#benefit-choice). Confirm the selected benefits before developing concepts. Confirm the concept before scripting. New storyboard sign-offs check the evidence for each core benefit. Use shot-relative cues to time graphics and sound after reviewing the footage.

For every product, [choose recorded music licensed for free commercial advertising](docs/music.md). The renderer supports trimming, fades and automatic level changes around effects. Keep the source and dated permission records in the local project.

[八个 Hook 的检查方法](docs/shot-review.md) · [逐步确认规则](docs/approvals.md) · [三项审查及交付命令](docs/inspection.md#three-pass-review)

首次使用可以直接发产品链接并说“根据这个产品页面帮我做个视频”。Codex 会先检查所需的工具和权限，再请你选择主卖点。

[跨品线端到端制作手册](docs/methodology.md) · [可复制的项目工作单](docs/campaign-workbook.md)

把一个产品的真实使用动作剪成 **15 秒、16:9** 的广告。脚本和分镜由创作者或 Codex 编写；命令行负责按帧组片、Seedance 全片生成与恢复、图层合成、混音和技术检查。适合多个 SKU 共用制作流程，每支片独立选故事和素材。

[观看可复现的台灯演示](docs/demo.mp4) · [查看逐镜审片图](docs/demo-contact.jpg) · [Tapo T300 分镜配置](examples/t300/project.json)

## 第一次运行

需要 Python 3.11+，以及带 libx264、AAC 的 FFmpeg 和 ffprobe。把两个程序加入 PATH，或分别设置环境变量 FFMPEG、FFPROBE 为可执行文件路径。核心剪辑器使用 Python 标准库，示例绘图额外使用 Pillow。以下命令在仓库根目录执行。

```sh
python -m pip install -r requirements-demo.txt
python -m studio init work/lamp --example desk-light
python tools/demo.py work/lamp
python -m studio plan work/lamp
python -m studio render work/lamp
```

Open `work/lamp/build/ad.mp4` to check the local toolchain. The offline fixture uses a button sound and no backing score. Add a verified recording for a production ad. The T300 importer takes only the picture from the old master and keeps the alert sound separate.

## 交给 Codex 制作一个新产品

在仓库根目录打开 Codex，提供产品链接和已有素材。可直接使用下面的简报。

> 用 $product-ad-director 为这个产品制作 15 秒英文广告。先查证候选卖点，给我一道选择题确定主卖点和辅助卖点。等我选完再提创意，创意确认后再写脚本和分镜。分镜确认后找实景照片，先用图生图做好所有首尾帧，再逐镜核对场景、故事线和运镜。用火山方舟 Seedance 图生视频完成全片，剪辑、加卖点和型号、审片并交付可编辑工程。产品页为……。本轮允许生成的素材总秒数为……。

从 [全片工作流](docs/seedance.md) 开始。新工程默认走 Seedance。需要 Python 3.11+、Pillow、FFmpeg、ffprobe、图生图工具和已开通的方舟模型。将 ARK_API_KEY 与 ARK_MODEL 放进调用进程环境，仓库不会自动读取其他项目的账户。

1. 先做完实景图、逐镜首尾帧和分镜表，运行 `python -m studio keyframes work/item`。查看整版画面，写下空间、叙事和运镜的审查意见。
2. `python -m studio produce work/item` 离线核查全片并列出新增秒数。缺图、替换图、文生图冒充图生图的错误声明、过期审查都会阻止正常提交。照片真实性仍须看原图与出处。
3. 在授权范围内使用 `python -m studio produce work/item --submit --max-seconds 16`。16 是示例素材上限。首尾帧决定画幅，生成 720p，无原生音轨。
4. 展示回片并获得用户确认，制作独立图层与音效，运行 `python -m studio produce work/item --resume`。只恢复已有任务，完成后输出 build/ad.mp4、clean.mp4、contact.jpg、technical.json 和 review.md。使用 $review-product-ad 完成审片。

旧版台灯和 T300 是独立的离线剪辑示例。只修改用户已有母片时，保留原项目与素材，不必重新生成全片。

## 用代码做片尾和弹窗

提供全画布原生字号的透明 PNG 生成器。把生成的路径写入 layers，设置出现和结束帧。品牌的正式 UI 需要使用授权素材时，可直接替换 PNG。

```sh
python tools/art.py title work/next-product --logo work/next-product/art/brand.png --descriptor "Smart Water Leak Sensor" --detail "Tapo Hub required. Sold separately."
python tools/art.py notice work/next-product --app "Tapo" --headline "Water Leak Detected" --body "Kitchen"
```

第一条从清单读取完整产品名。示例描述和限定语对应 T300，其他产品请使用其已核实文案。这两条命令分别写入 art/title.png、art/notice.png。

## 剪辑清单约定

| 字段 | 含义 |
|---|---|
| product / audience / benefit / evidence | Full model, audience, lead promise and source |
| claims / cues | Two or three core benefits with evidence, plus optional shot-relative events |
| shots | 顺序拼接。id 唯一，frames 总计 450。file 是工程内的相对路径，inFrame 按 30 fps 折算。源文件可以共用 |
| beat / action / cut / check | 脚本、具体动作与机位、衔接、可观察的验收条件。可额外写 prompt 控制单镜生成 |
| layers | 1920×1080 全画布 PNG，按数组顺序叠放。start 含首帧，end 不含尾帧 |
| audio | role 取 music、ambience、sfx、vo。start 为入点帧，gain 为线性音量，1 是原音量 |
| build/cache | 内容指纹缓存。改音轨复用已编码画面，改单镜只重算该素材段和总画面 |

建议用与镜头成片相同的宽高比准备素材。其他比例默认等比缩放并补边。局部放大、重构画幅、复杂转场可先放在对应 shot 的剪辑文件中。音轨在 15 秒处结束，音乐可提前制作收尾和淡出。导出会完整解码检查，并核对分辨率、帧数、帧率和声音时长。技术通过后，仍需按实际广告位规格和授权范围验收。

## Tapo 工程复用

本案例沿用已有的“咖啡杯”母片，五个镜头按实际切点分为日常、接缝、探测器、手机、片尾。片尾使用完整 **Tapo T300**。弹窗和提示音独立，可单独替换。导演版分镜中的单镜连续水路是新 take 的验收目标；本地母片中的漏水与探测器为相邻的两镜。品牌素材由原项目提供。

```sh
python -m studio init work/t300 --example t300
python tools/import_t300.py work/t300 "本机原项目/fresh-cut"
python -m studio plan work/t300
python -m studio render work/t300
```

导入器读取 master.mp4、alert.png、ending-v2.png，在本地重建分镜选段和分轨。Git 仓库包含配置与代码；客户母片、Logo、凭证和工作目录留在本机。

## 产品卖点与差异怎么拍

先把购买理由转成能拍出来的动作和结果，再决定用全屏、分屏还是局部标注。T300 实剪案例记录了如何展示顶部滴水与底部积水两种检测方式，以及放大镜对位、声音取舍和片尾简化。 [制作方法](.agents/skills/product-ad-director/references/product-proof.md) · [T300 实剪复盘](docs/t300-creative-review.md)

## 技能来源与验证

- 入口是 `$product-ad-director`，制作和审查分别由 `$video-maker` 和 `$review-product-ad` 接手。
- 新生成的人物和场景镜头须从实景图出发，使用图生图准备首尾帧。
- 音频按素材时长安排、可独立编辑的剪辑段和图层，参考了 Remotion 官方公开 skill。默认渲染器采用 FFmpeg。这里固定参考版本，方便回溯。[Remotion 剪辑指导](https://github.com/remotion-dev/skills/blob/95b307d6c8b2de01548b5c8f8a1e396c18c83bbd/skills/remotion-best-practices/remotion-markup/video-editing.md) · [音频指导](https://github.com/remotion-dev/skills/blob/95b307d6c8b2de01548b5c8f8a1e396c18c83bbd/skills/remotion-best-practices/remotion-markup/audio.md)

运行 `python -m unittest discover -s tests -v` 检查时间线与任务恢复。GitHub Actions 在干净环境生成台灯素材并导出成片，整个测试过程可离线运行媒体合成，无需生成服务密钥。
