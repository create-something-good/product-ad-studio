---
name: review-product-ad
description: Product Reviewer 负责第 6–8 个 Hook，分别审查产品事实、Taste 审美和物理真实性，每项都需要用户明确确认。
---

## Product Reviewer · Hook 6–8

接收 [Video Maker](../video-maker/SKILL.md) 的审片版。每次导出后按[审查表和命令](../../../docs/inspection.md#three-pass-review)逐项检查。同一 MP4 的三个结论要分别展示，每次收到明确回复后才进入下一项。

6. **基础事实审查**。逐项对照具体市场的 SKU、说明书、规格和授权示例。检查结构比例、安装位置、动作因果、附件依赖、数值、屏幕与声音来源。逐字核对广告语和片尾，写明画面能证明什么、哪些只是演示。片中不加 “Screen simulated.”、“Sample” 等样片提示，保留真实使用限制和必需披露。不能用提示字掩盖无依据的界面或夸张演示。记录来源、时间码、修正及复验，完成 `factReview`，运行 `python -m studio audit work/item --check-facts`。 提交事实依据和限制，等待 facts 确认。
7. **Taste 审美审查**。放下参数表，按初次观看顺序检查前两秒、视线落点、明暗色调、材质与动作可信度、切点和留白。复看字幕与产品边界、视觉层级、动效节制、音乐和音效时机、手机静音可读性、片尾停留。指出最弱一处及保留或修改理由。复查改动段及相邻切点。把第一轮摘要写入 `tasteReview.factsDigest`，完成独立结论，运行 `python -m studio audit work/item --check-taste`。 展示有声版和手机静音版，等待 taste 确认。
8. **物理真实性审查**。逐段跟踪固定点、受力、接触、重力、遮挡和动作连续性。例如放下纸袋时，核对提手两端是否始终固定在原袋面，松手后是否自然垂落。记录关键帧和复验结果，运行 `python -m studio audit work/item --check`，展示审片版和结论，等待 physics 确认后才能交付。

有问题就给出时间码和修改建议。换片后重新审查三项。只读检查验证记录和版本，不能识别画面或代替人工判断。

## 复看片段

打开目标工程的成片、storyboard.md 和 build/contact.jpg。先完整看一遍，再逐个检查切点前后约六帧。无法实际播放时说明检查的范围，音轨响度或画面截图无法单独证明配音听起来自然。

| 观看方式 | 观察什么 | 怎样把反馈变成修改 |
|---|---|---|
| 正常播放一次 | 观众能否复述谁、为什么、做了什么、有什么变化 | 把第一次缺失的因果环节写成一个具体镜头 |
| 静音并缩到手机大小 | 卖点、通知、完整产品名、必要限定语是否可读 | 改源图层的字级、入点、持续时间，复看压缩后的成片 |
| 暂停在接触和匹配点 | 物理接触、产品朝向、手势、光向和运动方向 | 写出错在第几帧，把一条局部 take 与已认可前后镜头对照 |
| 只听声音，再看口型或动作 | 音效重复或提前、型号读错、机器腔、音乐遮字 | 用手机扬声器试听，换干声、删冗句或移动单个音效 |
| 对照 PDP、广告位和授权资料 | SKU 外形及功能、功能所需附件、素材用途、投放地语言 | 把证据与声明逐项对应；需确认的声明留在审片单里 |

在 build/review.md 之外保存持久的 revisions.md；下次渲染会刷新自动生成的检查表。每条记录用「版本和时间码｜实际看到或听到什么｜对理解的影响｜最小修改｜复验状态」。例如「00:09.17｜卡片出现，母带和 SFX 各响一次｜像收到两条通知｜仅保留一次｜待复听」。technical.json 里的 SHA-256 可用于追溯这次审的是哪份 MP4。

对已认可画面，把注意力集中在改动及其相邻切点。音频修改时比较前后的视频流；单镜头替换时看它的两端。陈述依赖人工判断的剩余项，并区分“技术检查通过”“创意审片通过”和“可投放授权已核实”。

有多个功能演示时，静音看完后逐一复述每个功能解决的情境。逐帧确认事件发生、功能证据成立、结果出现的先后，避免字幕替画面补上缺失的接触动作。用实际导出帧检查标记是否落在对应部件上，且缩小后仍可辨认。用户只要求修改画面且保留原声时，可对导出前后的音频流做哈希比对。

## Review each buying reason

Use the [benefit and motion checklist](../../../docs/benefits-and-motion.md). Compare the muted clean and finished versions at phone size. Write down two or three distinct shopper outcomes, the evidence frame for each, and what each added layer explains. Merge duplicate specs. Check that an inset stays aligned, an effect clears before the next point, and no annotation fabricates a real test. Recheck with sound for a single coherent cue per event. Flag missing proof and any difference between the advertised condition and the footage.

## Check the recording and placement

Use the [music checklist](../../../docs/music.md). Match every music cue to a licensed recording and its terms. Listen for music hidden in imported ambience or masters. Reject code-generated backing tracks. Check the exact channel, commercial use, edit rights, credit, source and evidence hashes. Listen through the ending and verify each notification is heard once. Record the excerpt and mix results. Keep private music files out of Git and respect any redistribution limits.

## 景别与实物比例

执行[回片和成片复核](../../../docs/shot-review.md)。对每个实际剪入段记录景别、动作停顿、背景固定点和图层避让，每个核心卖点记录触发帧、结果帧和手机静音下的证据。展示前运行 `python -m studio audit work/item --check`。局部修改同时交付等速同步对比，保留前后切点。变速后重对音效和图层，更新本版审片记录。

按型号复核真实使用方式。先静音看无字版，逐项指出触发物、正确作用位置、响应设备和结果。再核对联动设置、附件、延迟和限制。不能用动效代替缺失的触发证据。

Hook 5 对照审过的规格、参照物和关键帧，检查靠近、接触、松手和稳定后的机身比例。固定机位对比同平面宽度比，移动机位确认透视变化能同时解释环境与产品。检查脚底承重、鞋袜、道具受力和安装间隙。发现局部放大、支架消失或比例跳变，标出帧号并退回复核。

Hook 5 和 6 都要逐帧看主体以外的固定物。对照桌角、桌沿、桌腿与地板交点、门框、柜体和墙缝，尤其是人物遮挡前后。伸缩、弯折、穿插、凭空增减或漂移须标记时间码，换用合格的局部镜头或重拍。

Hook 8 按实际剪入时长复查[景别与实物比例](../../../docs/approvals.md#景别与实物比例)。无用户明确同意的例外时，全景应为 0 秒。优先核验产品实景微距与场景特写的清晰度、物理比例和因果衔接。静音、手机大小下都要看清触发、接触与结果，字幕和动效避开证据部位。

## 用户确认与消费者复盘

按[逐步确认规则](../../../docs/approvals.md)分别展示原始视频和审片版。用户确认原始镜头后才能开始剪辑。复盘产品是什么、解决什么、与其他产品的区别、静音能记住的卖点、为什么会点击。记录具体答案和本版摘要，明确区分模拟判断与真实消费者反馈。用户确认成片后才能标记为最终版。

## 新生成广告的额外复核

先看实景原图、keyframes.jpg 和 direction.json，再把每条 Seedance 回片与对应首尾帧逐一比对。检查中间过程是否完成承诺，尤其注意人还在时提前熄灯、物体无接触移动、产品外形变化和灯位跳变。区分预审与成片验收。核对完整时间线覆盖的每条 take、回执与图层落点。缺少一段来源就退回制作，不能用拼图填补。验证干净母版没有烧录字幕，复查所有剪切点，包括同一 take 内的景别切换。

回片时逐一复查 direction.json 中的 realism 风险与 upgradeReview。先静音看升级镜头，再看字幕。若旧款也能完整解释这个动作，补充区分证据或收窄声明。不得将生成画面写成产品对测。

## 商业片片尾和机身稳定性检查

交给用户看剪辑前，逐段检查每一次产品出镜，包括背景中的机身、浴室和片尾。在同一镜头内比对支架、接触阴影与墙纹或接缝。检查位置、形状和尺寸变化。运镜允许连续的透视或缩放变化。局部漂移、轮廓变形和突变需要返工。用导出视频复验修过的区段。

片尾须有品牌方提供或可追溯的正式 Logo、完整型号和必要使用条件。将 Logo 作为独立图层合成，检查字标比例、留白、背景反差和手机预览可读性。机身上的标印或普通字体排出的品牌名不能代替片尾 Logo。能用动作看懂的内容不加字幕。发现 Logo 缺失、被遮挡或变形，先修正再交审。

## 型号与解释动效

片尾独立 Logo 和商品全名分别检查。例如型号行写 Tapo T150，不能只写 T150。生成素材锁定后用时间轴叠加动效。优先用一个短状态提示、图标或标注解释观众仅凭画面无法判断的功能。动效独立于机身，不能带动产品位移或遮盖关键动作。检测状态须能对应现场行为；没有覆盖验证时不要绘制指向人体的雷达束、精确范围或模拟 App 数据。动效可视化是说明，不能代替实机证据。

优先参考 [Remotion Skills](https://github.com/remotion-dev/skills) 的逐帧时序和缓动规则。需要 HTML/CSS 叠层和标题组件时参考 [HyperFrames Skills](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/skills.mdx)。需要产品镜头配合和节拍审查时参考 [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft)。在现有渲染器内可实现的独立图层无需切换全片管线。

## 成片衔接复查

逐个核对导出后的切点，在审片记录注明时间码、剪接动机、承接元素和观察结果。看切点前后各六帧，再正常速度连看。分别检查视线和运动方向、相邻景别、共同物体的位置与比例、光线变化、字幕是否抢拍，以及声音能否连接两个镜头。匹配剪接以输出画面实际对齐为准。图形变化不得掩盖产品漂移、镜头跳接或因果缺口。机械套用的转场需删除或改成服务信息的动作。

## 交付前必做

运行 [audit 并逐段填写 inspection.json](../../../docs/inspection.md)。逐帧看原始选段和压缩后成片，尤其注意中心位置稳定时支架仍可能消失。未解决的镜头保留 passed=false，标明时间码和重拍建议。禁止把模板、坐标统计或用户对其他版本的认可当作本版验收。
