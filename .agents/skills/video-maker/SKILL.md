---
name: video-maker
description: Video Maker 负责第 4、5 个 Hook。根据已确认的分镜制作关键帧、核算费用、选择视频模型、生成素材并用代码剪辑，也负责复用素材的局部改剪。
---

# Video Maker

读取 [Product Ad Director](../product-ad-director/SKILL.md) 确认的 project.json、分镜和卖点，按[确认规则](../../../docs/approvals.md)逐步推进。每次只询问当前节点。已有素材仅需重剪时，核实 takes 记录，保留原片，跳过新增生成。

## Hook 4 · 关键帧与费用

先运行 `python -m studio gate work/item storyboard`。以实景参考图为基础，展示首尾帧和关键中间帧，检查动作是否能连续完成。根据画质、动作难度、预算和可用权限推荐模型。列出模型、分辨率、逐镜时长、复用项、新增总秒数、单价依据和预估费用。价格无法核实时说明不确定性。等待用户确认 images，未获同意不得付费。

## Hook 5 · 生成与代码剪辑

核实 images 后采用确认的模型。当前内置生成接口是火山方舟 Seedance，改用其他模型前重新核实接口和费用并回到 Hook 4。先展示每条原始视频、推荐选段和风险，用户确认 takes 后才剪辑。用代码按实际动作帧控制剪辑、字幕、动效、音乐和音效。输出审片版后交给 [Product Reviewer](../review-product-ad/SKILL.md) 完成第 6–8 个 Hook。


## Choose existing music for every product

Follow [Music for product ads](../../../docs/music.md) for new videos and recuts. Select a recording available free for commercial advertising. Check the track, actual placement, edits and attribution. Save the source, dated terms and hashes privately. Do not compose BGM or a rhythm bed with code. Audition several recordings with the pictures. Trim a musical phrase to the action, leave space for effects and let it resolve on the product. Keep the source audio and licensing files out of Git.

## 先检查真实感和升级价值

先读[真实感与型号差异检查](../../../docs/approvals.md#真实感与型号差异检查)。以真实家庭、合理安装比例和人物自然动作为选择标准。用对照型号的来源把共有功能和升级功能分开，提前选出差异证据镜头，不能虚构旧款表现。整组图片生成后逐镜记录尺寸、安装、光线、动作、连续性和待复验风险。先纠正出入方向、光源或产品外形错误，再展示给用户。

## 先让动作证明卖点

Use [visible proof](../product-ad-director/references/product-proof.md) to connect the two or three benefits in a single story. Follow the [shot guide](../product-ad-director/references/directing.md) to plan all 450 frames and their acceptance checks. Run `python -m studio init work/<slug> --product "<name>"` and replace the placeholders.

## 提交前必须执行的检查

1. 找实际场景的照片或实拍定帧，打开原图核对出处和可用范围。产品白底图只能辅助校准外形。人物和场景一律禁止文生视频，也禁止先凭文字想象场景再拿它冒充实景依据。
2. 使用 imagegen 或可用的图生图工具，以实景原图生成首帧，再把首帧作为图像输入生成不同的尾帧。长镜头若包含中途触发、接触或反转，另做关键中间帧。保存来源、工具、编辑指令和文件摘要。备齐全部镜头后再审图。
3. 执行 `python -m studio keyframes work/<slug>`。必须打开 keyframes.jpg 对照 storyboard.md。按镜头检查空间、人物、产品真实尺寸、光源和动作端点。连看全片检查因果与视线，再检查机位、焦距、移动方向、速度和剪切动机。若静态首尾帧已经跳轴或穿帮，先返工图片。不要把修复交给视频模型。
4. 写出自己的具体审查意见，按文档保存 direction.json。导演自审后还要单独等待用户确认。重新运行 produce 预检。缺少实景依据、首尾帧、审查记录或必要授权时，暂停相应任务并说明原因。绝不跳过检查或退回文生视频。

## 生成和剪辑

在已授权用量内使用 `produce --submit --max-seconds N`，用 `produce --resume` 恢复。所有新片画面用 Seedance 图生视频。看完整条视频，按动作择段、变换景别、判断是否只需补一个镜头。禁止用静帧推拉、官网视频拼接或示意样片代替生成成片。

把独立卖点、型号、附件要求和必要的画面标记做成可替换图层，检查每个标记实际落点。按[声音指导](../product-ad-director/references/sound.md)处理环境声、动作音与可选旁白。输出母版和成片，用同仓库 review-product-ad 完成审片。记录返工时间码与复验结果，交付 MP4、脚本、关键帧、素材依据、生成用量和可编辑工程。未经授权不发布客户素材。

成片前执行 [商业片片尾和机身稳定性检查](../review-product-ad/SKILL.md#商业片片尾和机身稳定性检查)。在片尾使用可追溯的正式品牌 Logo，保留清楚的型号和必要条件。逐段检查所有产品出镜，包含背景和浴室。

## Product Ad Studio 剪辑风格

用实景特写串起使用场景、关键动作和结果。先在素材里标出动作发生的帧，再确定切点和音效落点。结果镜头要留到观众看懂，音乐节拍不能截断动作。画面已有明确结果时，省去重复解说。需要说明隐藏功能时，一次只展示一个信息点。

分镜过审前，在 project.json 的每条 cut 里说明三个问题。为什么此刻切，哪一个画面或声音元素承接，下一镜给观众什么新信息。优先设计由动作触发的剪接，再按场景尝试形状匹配、同机位划变、视线接剪、景别递进或声音先入。选用的效果必须能说明场景、时间或功能差异。没有动机的转场优先用干净的硬切。

先按实际焦点、物体相对位置、进出画方向和素材余量核对首尾帧。做昼夜对照时，构图、人物进门方向和关键道具要一致，变化由光线承担。用机身形状匹配剪接时，先对齐机身中心、边缘和朝向，避开漂移和尺寸突变。用声音接剪时，区分空间延续和新的场景。

原始回片确认后，先做一版只含画面和声音的短剪，测试故事能否独立成立。再加入少量说明动效。对照镜头可以用逐帧可复现的遮罩，后期字幕和图标使用一致的尺寸与动画曲线。优先使用品牌资产或专业 SVG 图标库，例如 [Lucide](https://github.com/lucide-icons/lucide)。在项目中保留素材来源、切点和动效脚本。

详见 [镜头指导](../product-ad-director/references/directing.md) 和 [成片衔接复查](../review-product-ad/SKILL.md#成片衔接复查)。

## 实景中的产品和连续动作

将[逐段审片](../../../docs/inspection.md)提前到分镜设计。安装类镜头同时准备真实场景和官方安装参考。让产品从首尾帧到原始视频都在场景内，禁止贴图补机身。将跨镜动作拆成可见阶段，提前安排接触点、承重和稳定状态。片尾按审定构图锁定。给项目填写正式 displayName。
