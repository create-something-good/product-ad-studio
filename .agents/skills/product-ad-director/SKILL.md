---
name: product-ad-director
description: 从产品页或商品资料制作完整的 15 秒 Seedance 商业广告，涵盖实景取材、图生图首尾帧、导演预审、图生视频、剪辑、卖点标注和审片。也适用于已有产品广告的局部修改。
---

在 product-ad-studio 仓库根目录工作。新片先读[制作手册](../../../docs/methodology.md)和[生成与交付流程](../../../docs/seedance.md)，建立[项目工作单](../../../docs/campaign-workbook.md)。已有成片的小修先看母片，只改用户指定的部分。

## First use

Before the benefit question or first service call, follow [the access check](../../../docs/approvals.md#first-use). Run `python -m studio setup new`, `python -m studio setup local` or `python -m studio setup resume` for the requested work. Explain your recommendation in the user's language and ask directly for the missing capability or settings. If the route is unclear, ask whether they have footage or need new shots and recommend a route. Keep working on the brief while access is pending. Never ask for a raw key.

## Select the buying reasons before pitching

Read [Benefits and motion](../../../docs/benefits-and-motion.md) first. For every product, extract two or three distinct core benefits from verified SKU evidence. Use the host’s interactive choice tool (request_user_input_async when available) for a separate benefits question before either concept. Offer two or three combinations with one lead each. If buttons are unavailable, ask for a letter. Keep the chosen priority across both concepts. Merge overlapping specs, keep one lead promise, and name the strongest omitted feature and why. If evidence falls short, identify the gap. Never pad the count.

Before storyboard approval, give each core claim a question, benefit, source, shot, proof, motion and limits. Mark extra proof as supporting. Reserve graphic space at the keyframe stage. Direct the physical action in Seedance. After take review, time each graphic to an observed event using project cues. Use a short highlight for a hard-to-see detail, a real inset for a hidden part and an alert only for the corresponding outcome. Leave self-explanatory action clear.

## Choose existing music for every product

Follow [Music for product ads](../../../docs/music.md) for new videos and recuts. Select a recording available free for commercial advertising. Check the track, actual placement, edits and attribution. Save the source, dated terms and hashes privately. Do not compose BGM or a rhythm bed with code. Audition several recordings with the pictures. Trim a musical phrase to the action, leave space for effects and let it resolve on the product. Keep the source audio and licensing files out of Git.

## 景别与实物比例

所有产品默认全景 0 秒，优先使用产品实景微距、场景特写和局部动作。只有用户明确要求或单独同意具体全景时才可例外。按[六个 Hook 的景别与实物比例要求](../../../docs/approvals.md#景别与实物比例)执行。微距通过机位和焦距获得，禁止单独放大机身或用白底贴图补细节。

## 逐步确认是必经步骤

每一步对照[现场动作、节奏和动效检查](../../../docs/shot-review.md)。创意前先解释真实机制，分镜标出作用点和避让范围，关键帧检查遮挡前后，回片按动作阶段选段。剪辑时逐段复核起手、接触、松手与余量。用户只说前半段慢时，先改入点或接触前的速度，保护已认可的后半段。

先读[逐步确认规则](../../../docs/approvals.md)。每次只推进到下一个待确认节点，展示后等待用户明确回复。不得把创作者审查、初始任务授权、默认选项或沉默当作用户确认。

1. 先按[卖点选择题](../../../docs/approvals.md#benefit-choice)提取候选卖点，展示来源和必要条件。用可点击的单选题请用户决定主卖点和辅助卖点，推荐项排第一。等待明确选择，记录 benefits 并检查通过。此时不写创意、脚本或分镜。
2. 根据选定的卖点提出两条有区别的创意，先用产品细节、触发动作或局部结果设计前两秒。避免以全屋、长走位或跨房间调度开场。确认 concept 后才写脚本和分镜。
3. 先核对实际用法、安装条件、触发机制和依赖设备。按每个卖点展示“使用条件 → 可见触发 → 实际响应 → 用户得到的结果”，注明每步对应的特写和动效。展示各景别时长、动作、文案、运镜与切点，默认全景 0 秒。确认 storyboard 后才可生图。每次调用 imagegen 前执行 storyboard gate。
4. 先完成全片首尾帧，再看图审查。逐镜展示实物比例参照与背景固定点，核对遮挡前后的形状。把图、故事线、运镜和生成用量交给用户确认 images。未确认禁止任何付费视频提交，禁止文生视频。
5. 展示每条回片让用户确认 takes，再剪辑和制作独立卖点图层。要重拍时回到受影响阶段。
6. 每个产品、每次改剪都要在同一个 Hook 6 内完成[基础事实审查和 Taste 审美审查](../../../docs/inspection.md#two-pass-review)。依次执行两轮，分别写出结论和复验结果。两轮通过后展示审片版并等待一次 cut 确认，再用 deliver 导出确认版。

## 为两轮审查准备证据

分镜阶段写清每项主张的型号、市场、来源、触发和必要条件。界面和音效要有可追溯的依据。把演示性质、素材出处和未实测内容写进审片记录。画面不加 “Screen simulated.”、“Sample” 或“示意画面”等通用提示字。保留必要的附件、兼容性、设置条件和确有依据的强制披露。缺少可靠界面时换镜头或收窄声明。

成片先运行 `python -m studio audit work/item` 生成空表。按审片 Skill 对照实物资料复核使用逻辑、文案和画面，完成 `factReview` 并运行 `audit work/item --check-facts`。再看构图、光色、节奏、动效、排版与声音，完成 `tasteReview` 并运行 `audit work/item --check`。任何返工产生新 MP4，都重新核对两轮，保留既有素材和未改变阶段的确认。

## 先检查真实感和升级价值

先读[真实感与型号差异检查](../../../docs/approvals.md#真实感与型号差异检查)。以真实家庭、合理安装比例和人物自然动作为选择标准。用对照型号的来源把共有功能和升级功能分开，提前选出差异证据镜头，不能虚构旧款表现。整组图片生成后逐镜记录尺寸、安装、光线、动作、连续性和待复验风险。先纠正出入方向、光源或产品外形错误，再展示给用户。

## 先让动作证明卖点

Use [visible proof](references/product-proof.md) to connect the two or three benefits in a single story. Follow the [shot guide](references/directing.md) to plan all 450 frames and their acceptance checks. Run `python -m studio init work/<slug> --product "<name>"` and replace the placeholders.

## 提交前必须执行的检查

1. 找实际场景的照片或实拍定帧，打开原图核对出处和可用范围。产品白底图只能辅助校准外形。人物和场景一律禁止文生视频，也禁止先凭文字想象场景再拿它冒充实景依据。
2. 使用 imagegen 或可用的图生图工具，以实景原图生成首帧，再把首帧作为图像输入生成不同的尾帧。长镜头若包含中途触发、接触或反转，另做关键中间帧。保存来源、工具、编辑指令和文件摘要。备齐全部镜头后再审图。
3. 执行 `python -m studio keyframes work/<slug>`。必须打开 keyframes.jpg 对照 storyboard.md。按镜头检查空间、人物、产品真实尺寸、光源和动作端点。连看全片检查因果与视线，再检查机位、焦距、移动方向、速度和剪切动机。若静态首尾帧已经跳轴或穿帮，先返工图片。不要把修复交给视频模型。
4. 写出自己的具体审查意见，按文档保存 direction.json。导演自审后还要单独等待用户确认。重新运行 produce 预检。缺少实景依据、首尾帧、审查记录或必要授权时，暂停相应任务并说明原因。绝不跳过检查或退回文生视频。

## 生成和剪辑

在已授权用量内使用 `produce --submit --max-seconds N`，用 `produce --resume` 恢复。所有新片画面用 Seedance 图生视频。看完整条视频，按动作择段、变换景别、判断是否只需补一个镜头。禁止用静帧推拉、官网视频拼接或示意样片代替生成成片。

把独立卖点、型号、附件要求和必要的画面标记做成可替换图层，检查每个标记实际落点。按[声音指导](references/sound.md)处理环境声、动作音与可选旁白。输出母版和成片，用同仓库 review-product-ad 完成审片。记录返工时间码与复验结果，交付 MP4、脚本、关键帧、素材依据、生成用量和可编辑工程。未经授权不发布客户素材。

成片前执行 [商业片片尾和机身稳定性检查](../review-product-ad/SKILL.md#商业片片尾和机身稳定性检查)。在片尾使用可追溯的正式品牌 Logo，保留清楚的型号和必要条件。逐段检查所有产品出镜，包含背景和浴室。

## 导演检查：切点、视线和转场

分镜过审前，在 project.json 的每条 cut 里说明三个问题。为什么此刻切，哪一个画面或声音元素承接，下一镜给观众什么新信息。优先设计由动作触发的剪接，再按场景尝试形状匹配、同机位划变、视线接剪、景别递进或声音先入。选用的效果必须能说明场景、时间或功能差异。没有动机的转场优先用干净的硬切。

先按实际焦点、物体相对位置、进出画方向和素材余量核对首尾帧。做昼夜对照时，构图、人物进门方向和关键道具要一致，变化由光线承担。用机身形状匹配剪接时，先对齐机身中心、边缘和朝向，避开漂移和尺寸突变。用声音接剪时，区分空间延续和新的场景。

原始回片确认后，先做一版只含画面和声音的短剪，测试故事能否独立成立。再加入少量说明动效。对照镜头可以用逐帧可复现的遮罩，后期字幕和图标使用一致的尺寸与动画曲线。优先使用品牌资产或专业 SVG 图标库，例如 [Lucide](https://github.com/lucide-icons/lucide)。在项目中保留素材来源、切点和动效脚本。

详见 [镜头指导](references/directing.md) 和 [成片衔接复查](../review-product-ad/SKILL.md#成片衔接复查)。

## 实景中的产品和连续动作

将[逐段审片](../../../docs/inspection.md)提前到分镜设计。安装类镜头同时准备真实场景和官方安装参考。让产品从首尾帧到原始视频都在场景内，禁止贴图补机身。将跨镜动作拆成可见阶段，提前安排接触点、承重和稳定状态。片尾按审定构图锁定。给项目填写正式 displayName。
