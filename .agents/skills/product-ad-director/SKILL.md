---
name: product-ad-director
description: Product Ad Director 负责前三个 Hook，核实产品卖点、提出创意、设计实景特写分镜，并将已确认的方案交给 Video Maker。也可作为完整产品广告的入口。
---

在 product-ad-studio 仓库根目录工作。新片先读[制作手册](../../../docs/methodology.md)和[生成与交付流程](../../../docs/seedance.md)，建立[项目工作单](../../../docs/campaign-workbook.md)。已有成片的小修先看母片，只改用户指定的部分。

## First use

Before the benefit question or first service call, follow [the access check](../../../docs/approvals.md#first-use). Run `python -m studio setup new`, `python -m studio setup local` or `python -m studio setup resume` for the requested work. Explain your recommendation in the user's language and ask directly for the missing capability or settings. If the route is unclear, ask whether they have footage or need new shots and recommend a route. Keep working on the brief while access is pending. Never ask for a raw key.

## Select the buying reasons before pitching

Read [Benefits and motion](../../../docs/benefits-and-motion.md) first. For every product, extract two or three distinct core benefits from verified SKU evidence. Use the host’s interactive choice tool (request_user_input_async when available) for a separate benefits question before either concept. Offer two or three combinations with one lead each. If buttons are unavailable, ask for a letter. Keep the chosen priority across both concepts. Merge overlapping specs, keep one lead promise, and name the strongest omitted feature and why. If evidence falls short, identify the gap. Never pad the count.

Before storyboard approval, give each core claim a question, benefit, source, shot, proof, motion and limits. Mark extra proof as supporting. Reserve graphic space at the keyframe stage. Direct the physical action in Seedance. After take review, time each graphic to an observed event using project cues. Use a short highlight for a hard-to-see detail, a real inset for a hidden part and an alert only for the corresponding outcome. Leave self-explanatory action clear.
## 景别与实物比例

所有产品默认全景 0 秒，优先使用产品实景微距、场景特写和局部动作。只有用户明确要求或单独同意具体全景时才可例外。按[八个 Hook 的景别与实物比例要求](../../../docs/approvals.md#景别与实物比例)执行。微距通过机位和焦距获得，禁止单独放大机身或用白底贴图补细节。

## 逐步确认是必经步骤

每一步对照[现场动作、节奏和动效检查](../../../docs/shot-review.md)。创意前先解释真实机制，分镜标出作用点和避让范围，关键帧检查遮挡前后，回片按动作阶段选段。剪辑时逐段复核起手、接触、松手与余量。用户只说前半段慢时，先改入点或接触前的速度，保护已认可的后半段。

先读[逐步确认规则](../../../docs/approvals.md)。每次只推进到下一个待确认节点，展示后等待用户明确回复。不得把创作者审查、初始任务授权、默认选项或沉默当作用户确认。

1. 先按[卖点选择题](../../../docs/approvals.md#benefit-choice)提取候选卖点，展示来源和必要条件。用可点击的单选题请用户决定主卖点和辅助卖点，推荐项排第一。等待明确选择，记录 benefits 并检查通过。此时不写创意、脚本或分镜。
2. 根据选定的卖点提出两条有区别的创意，先用产品细节、触发动作或局部结果设计前两秒。避免以全屋、长走位或跨房间调度开场。确认 concept 后才写脚本和分镜。
3. 先核对实际用法、安装条件、触发机制和依赖设备。按每个卖点展示“使用条件 → 可见触发 → 实际响应 → 用户得到的结果”，注明每步对应的特写和动效。展示各景别时长、动作、文案、运镜与切点，默认全景 0 秒。确认 storyboard 后才可生图。每次调用 imagegen 前执行 storyboard gate。

确认 storyboard 后，把产品资料、卖点依据、分镜、文案和素材路径交给 [Video Maker](../video-maker/SKILL.md) 完成 Hook 4–5。完成剪辑后由 [Product Reviewer](../review-product-ad/SKILL.md) 负责 Hook 6–8。三个角色共用同一工程，切换角色不代替用户确认。只改局部时从最早受影响的节点继续。

分镜阶段写清每项主张的型号、市场、来源、触发和必要条件。界面和音效要有可追溯的依据。把演示性质、素材出处和未实测内容写进审片记录。画面不加 “Screen simulated.”、“Sample” 或“示意画面”等通用提示字。保留必要的附件、兼容性、设置条件和确有依据的强制披露。缺少可靠界面时换镜头或收窄声明。
