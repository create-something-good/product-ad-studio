# Product Ad Studio

[跨品线端到端制作手册](docs/methodology.md) · [可复制的项目工作单](docs/campaign-workbook.md)

把一个产品的真实使用动作剪成 **15 秒、16:9** 的广告。脚本和分镜由创作者或 Codex 编写；命令行负责按帧组片、可选的 Seedance 单镜头生成、图层合成、混音和技术检查。适合多个 SKU 共用制作流程，每支片独立选故事和素材。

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

打开 `work/lamp/build/ad.mp4`。台灯镜头、动作、音效、标题和音乐均可在本地生成，适合检查新机器的工具链。这支动画演示用来验证剪辑流程；T300 案例展示如何接入商业片母版。

## 换成自己的产品

```sh
python -m studio init work/next-product --product "完整品牌和型号"
```

在仓库中打开 Codex，可以直接提交下面这条制作简报。两个仓库级 skill 在 [.agents/skills](.agents/skills)；其他支持 Agent Skills 的工具也可读取对应 SKILL.md。

> 用 $product-ad-director 为 work/next-product 制作 15 秒美国英语广告。产品页是……，授权产品照和现场素材在……。受众是……，主推卖点是……。先交付完整脚本、分镜和需要补拍的镜头。预算是……。涉及手与产品接触的动作先给我看首尾帧。默认用现场声和音乐，根据画面决定是否需要一句旁白。

1. 核对 PDP、SKU、附件和主张依据。用 [制作简报](docs/brief.md) 记录权益和素材来源。选择一个具体用户动作。
2. 编辑 `project.json`，写出每镜的叙事意图、可见动作、入出点和验收依据。运行 `python -m studio plan work/next-product` 导出完整的 storyboard.md。按创作需要增减镜头。
3. 将已选实拍放进 shots/。需要补镜时，参考下节，或用现有 imagegen skill 基于授权产品照编辑同机位首尾帧。把可用 take 的相对路径和选段写回 file、inFrame。
4. 将透明 PNG 图层放进 art/，将音乐、同期环境声、SFX 或可选配音放进 audio/。在清单中写入点和音量。品牌名、UI 和可读限定语在代码后期合成。
5. 运行 render，再用 `$review-product-ad` 评审工作目录内的成片，写清时间码、问题和单项修复。输出到 build/ 的 ad.mp4、contact.jpg、technical.json、review.md 均对应当次导出。将人工意见放在工程根的 revisions.md。

项目的 render 使用选定的镜头和外置声音轨。需要使用现场收音时，先提取干净底轨，按 ambience 条目加入。需要人声时录制或导入已选的干声，混音器按实际时长避让音乐。详见 [配音与混音](.agents/skills/product-ad-director/references/sound.md)。

## 分镜调用和费用控制

优先用已有的授权实拍。需要生成时，一次命令只对应一个镜头的一次 take。这里直接连接火山方舟。输入本地首帧和可选尾帧，输出 720p，关闭模型原生音频。最终合成为 1080p，生成素材的原始细节取决于输入分辨率。确认开通的模型支持首尾帧、所选时长及分辨率后，将模型或接入点 ID 放入 ARK_MODEL。把 ARK_API_KEY 作为当前进程的密钥环境变量注入。仓库中的 .env.example 只列变量名，程序直接读取进程环境。

```sh
python -m studio generate work/next-product action --first work/next-product/references/start.png --last work/next-product/references/end.png
python -m studio generate work/next-product action --first work/next-product/references/start.png --last work/next-product/references/end.png --take v1 --submit
python -m studio generate work/next-product action --take v1 --resume
```

第一条只输出分镜、时长、参考帧摘要和提示词。第二条会向当前账号提交一次收费请求，使用时间向上取整且至少 4 秒，剪辑可选取其中一段。第三条用已保存的 task ID 查询并下载。网络超时后保留本地 `.ark/<shot>/<take>/`，状态不明时在方舟控制台核实，将已有任务 ID 写回该目录 task.txt 再恢复。下载成功后在 `takes/<shot>/v1.mp4` 预览，再把选中版本写进 project.json。每个新增 take 都是独立决策；费用以账号实际账单为准。[方舟生成任务 API](https://api.volcengine.com/api-docs/view?action=CreateContentsGenerationsTasks&serviceCode=ark&version=2024-01-01) · [Seedance 提示词指南](https://docs.volcengine.com/docs/ark/seedance-2-5-prompt-guide)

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
| product / audience / benefit / evidence | 完整型号、使用者、单一利益点、来源说明 |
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

- 本仓库的 [product-ad-director](.agents/skills/product-ad-director/SKILL.md) 和 [review-product-ad](.agents/skills/review-product-ad/SKILL.md) 是为该项目编写的技能。前者调度脚本、分镜与声音，后者输出带时间码的修改意见。
- 如环境有 OpenAI imagegen，可按导演 skill 的参考图编辑流程制作同机位关键帧。已有授权首尾帧可直接作为输入。
- 音频按素材时长安排、可独立编辑的剪辑段和图层，参考了 Remotion 官方公开 skill。默认渲染器采用 FFmpeg。这里固定参考版本，方便回溯。[Remotion 剪辑指导](https://github.com/remotion-dev/skills/blob/95b307d6c8b2de01548b5c8f8a1e396c18c83bbd/skills/remotion-best-practices/remotion-markup/video-editing.md) · [音频指导](https://github.com/remotion-dev/skills/blob/95b307d6c8b2de01548b5c8f8a1e396c18c83bbd/skills/remotion-best-practices/remotion-markup/audio.md)

运行 `python -m unittest discover -s tests -v` 检查时间线与任务恢复。GitHub Actions 在干净环境生成台灯素材并导出成片，整个测试过程可离线运行媒体合成，无需生成服务密钥。
