# 用户逐步确认

## First use

At the start of Hook 1, identify the work from the brief and available assets. If it is unclear, ask whether the user has usable footage or needs new shots. Recommend local editing when the footage already covers the action. Give the user a concrete recommendation and explain what to request from their admin. This check belongs to the eight approval steps.

| Task | Offline command | What to ask for |
| --- | --- | --- |
| Edit, review or export local footage | `python -m studio setup local` | No generation API. Use the supplied files and local FFmpeg. |
| Retrieve a previously submitted remote task | `python -m studio setup resume` | Access to the original Ark task via `ARK_API_KEY`. Use `--resume` and do not submit another job. |
| Generate new shots | `python -m studio setup new` | Check for an image editor such as Codex imagegen. For video, recommend [Volcengine Ark](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) with Seedance 2.5 Flash if the account supports first and last frames at 720p. Ask only for missing settings. |

If both video settings are missing, ask directly in the user's language.

> I recommend Seedance 2.5 Flash through Volcengine Ark because it can use our approved first and last frames. Can you or your admin configure an authorized API key in `ARK_API_KEY` and the enabled model or endpoint ID in `ARK_MODEL` for this session? Please use your secret manager and tell me when it's ready. Keep the key private. I can work on the brief and concepts meanwhile.

Check image editing separately in the host. If unavailable, recommend enabling an approved image-to-image tool or supplying verified keyframes with their source and edit history. If the team uses a different provider, ask which approved endpoint they can access and check adapter compatibility before promising generation. The current video adapter targets Ark in Beijing. Confirm that the reference material can go there. Never reuse another project's credentials without permission.

Setup checks only the calling process. It cannot confirm permissions, model availability, quota or pricing. For an access error, ask the admin to verify the account and model or original task. Check an uncertain submission in Ark before retrying. Continue offline work within existing approvals.

At Hook 4, show the actual model, keyframes, per-shot durations, total new seconds and applicable charges or pricing uncertainties. Wait for explicit approval before paid generation. The 15-second edit can require more than 15 seconds of raw footage. A model change requires renewed approval.

## Benefit choice

**第 1/8 个 Hook 只选卖点。** 核对型号、市场、受众、产品页和说明书。用用户的语言列出有依据的候选卖点、各自能解决的问题和必要条件。用 `python -m studio benefits work/item` 检查选项。这个命令只展示选择题，不记录同意。

优先使用当前客户端的交互式单选题（可用时调用 `request_user_input_async`），给出 2～3 组短选项。每组第一个是主卖点，其余 1～2 个是辅助卖点。推荐项排第一，说明理由。允许用户另选组合或调换主次，修改后重新展示选择题。只核实到两个卖点时可让用户决定主次，不为凑选项虚构功能。证据不足时先报告缺口。没有按钮时用字母选项并等待回复。

例如，面向可能不在家的 T300 用户，建议优先讲清楚漏水后如何收到提醒。手机通知需要兼容的 Hub。展示选项前提供对应市场的产品资料。

**这支片最想让用户记住什么？**

- A｜优先讲手机漏水提醒，辅助讲滴水和积水检测（推荐）
- B｜优先讲滴水和积水检测，辅助讲本地报警
- C｜优先讲本地报警，辅助讲手机漏水提醒

此时不展示创意、台词、脚本或分镜。默认勾选、初始需求和“继续”均不构成选择。只在收到真实选择后写入 `choice`，用原回复执行 `python -m studio confirm work/item benefits --reply "实际选项字母或按钮原文"`。若回复含糊或要求换组合，先更新选项，再请用户点选。检查 `python -m studio gate work/item benefits` 后才提创意。创意另选一次，`gate work/item concept` 通过后才写脚本。

在新建的 project.json 里先填写 product 和 audience，保留占位镜头。按下面的格式填写 benefitSelection。实际项目使用查证过的来源。选项标签为大写字母，choice 初始留空。

```json
{
  "market": "US",
  "candidates": {
    "alert": {"benefit": "手机收到漏水通知", "source": "https://www.tp-link.com/us/smart-home/smart-sensor/tapo-t300/", "limits": "需要兼容的 Tapo Hub 和 App 设置"},
    "water": {"benefit": "检测滴水和积水", "source": "https://www.tp-link.com/us/smart-home/smart-sensor/tapo-t300/", "limits": "水需要接触对应探针"},
    "alarm": {"benefit": "现场响起警报", "source": "https://www.tp-link.com/us/smart-home/smart-sensor/tapo-t300/", "limits": "不保证在其他房间能听见"}
  },
  "options": {"A": ["alert", "water"], "B": ["water", "alarm"], "C": ["alarm", "alert"]},
  "recommended": "A",
  "reason": "用户外出时最关心能否及时得知漏水。",
  "choice": ""
}
```

按已选顺序把 benefit、source、limits 原样写入核心 claims，再补分镜证据。辅助卖点也是核心 claims。只有佐证细节才标 supporting，不得用它夹带未选卖点。主次、范围或依据变化后，从卖点重新确认。只调剪辑且卖点不变时保留原确认。已确认回片的旧项目仍可本地复看，重新交付前须补齐三项审查和确认，旧记录不能授权新增生成。程序只核对记录，无法识别代答。

## Eight approvals

逐步使用[现场动作、节奏和动效检查](shot-review.md)。修改既有片段时回到最早受影响的节点。只改剪辑、速度、音效或图层时重新执行成片审查，原始回片和生成用量未变的部分保留原确认。

每一步展示当次素材，说明下一步会做什么，然后等待用户明确同意。只在收到肯定答复后，运行 `python -m studio confirm work/item 阶段名 --reply "用户本次确认的原话"`。不要代答、预填、批量批准或复用旧同意。用户要求修改时先修改，再次展示。对方只问问题、没有回复或说继续讨论，都不代表批准。记录只用于本机审计，不能独立鉴定回复人身份。

| 阶段 | 先展示 | 用户同意后开放 |
| --- | --- | --- |
| benefits | 候选卖点、来源、必要条件和 2～3 组选择题，标明主次和推荐理由 | 仅按用户选定的卖点提出创意 |
| concept | 至少两条创意、开头两秒的吸引点、目标人群和购买理由 | 逐秒脚本和分镜 |
| storyboard | 逐镜时间、景别时长、全景理由、场景、动作、卖点依据、字幕、运镜及衔接 | 查找实景、图生图首尾帧及关键中间帧 |
| images | 整套图片与原图、尺寸来源和比例对照、导演检查、每条生成时长、模型、本轮总秒数和计费说明 | 仅本版本 Seedance 图生视频 |
| takes | 全部原始回片或逐镜视频预览、穿帮问题及取舍 | 剪辑、卖点标注、音效与审片版 |
| facts | 成片、产品依据、功能演示与必要条件 | Taste 审美审查 |
| taste | 构图、节奏、声画同步和手机静音预览 | 逐镜物理真实性审查 |
| physics | 关键帧、接触与运动连续性、复验、成片及消费者视角复盘 | 导出本版。发布或投放另需授权 |

Product Ad Director 负责前三项，Video Maker 负责 images 和 takes，Product Reviewer 负责最后三项。按[三项审查](inspection.md#three-pass-review)分别展示结论并等待用户确认。旧命令 `cut` 是 `physics` 的别名，旧版 cut.json 不能代替三次确认。

按阶段使用 `python -m studio gate work/item storyboard` 等命令检查。每次调用外部图片工具之前必须运行 storyboard 检查，失败就停止。CLI 只能约束本仓库的调用路径，无法拦截外部工具本身。keyframes 会再次检查。单镜和整片付费提交都检查 images，导演审查无法替代用户确认。修改镜头内容需重新确认分镜，替换参考图、模型、take 或任务时长需重新确认图片及用量。修改成片需重新看片。恢复已付费视频可用 --resume，不得借此提交新任务。旧工程只读回放和本地复现保留兼容；新付费调用同样须经过检查。

## 怎样填写项目

- 新工程保留 stagedReview 为 true。先确认 benefits，再在 project.json 中填写 creative，含 options 对象（至少两个方向）、choice（所选键）、hook 和 audienceGoal。先填 product、audience、benefit 和 evidence，然后记录 concept。
- Fill in scene, camera, prompt, first and last for each shot. Use [two or three core benefits](benefits-and-motion.md) in claims, with benefit, question, source, shot, proof, motion and limits. Mark extra evidence as supporting. Run plan and show the result. Use the shots needed to demonstrate those benefits. A single take can cover several beats.
- 填写 model 为实际使用的 ARK_MODEL。按 [生成流程](seedance.md) 完成关键帧、审查、离线 produce 用量预览。向用户同时展示图片、故事线及付费范围，获得 images 确认后再提交。
- 回片后看每条视频，向用户展示并等待 takes 确认。剪辑后以普通消费者的视角检查商品、问题、差异、记忆点及下一步行动。在 consumer-review.json 中填 product、problem、difference、recall、nextAction 和 build/technical.json 里的 sha256。同时完成[逐段审片表](inspection.md)。依次确认 facts、taste、physics 后运行 `python -m studio deliver work/item`，得到 delivery/approved.mp4。
- .approvals 只存本地。不要把聊天记录、个人信息、凭证、生成任务回执或客户素材推送到仓库。审核签名防止误用旧记录，不能证明素材本身真实。

## 景别与实物比例

1. Hook 1 核实卖点，展示选择题，等待用户确认主次。
2. Hook 2 先读具体型号的产品资料、使用说明和安装示例，确认使用者、安装位置、触发条件、设备响应、依赖配件及限制。创意默认全景 0 秒，以产品实景微距、局部动作和场景特写表达每个核心卖点。避免全屋、跨房间、长距离行走或以交代环境为主的镜头。
3. 新分镜在各 shot 的 `framing` 数组里按剪入顺序填写分段。每段的 `frames` 为正整数，总和等于该镜帧数。`scale` 选 wide、medium、close 或 macro。`detail` 写可见证据，wide 另填 `wideReason` 说明近景交代不了什么。运行 plan 展示各景别秒数和切换点。按最终时间线计时，不能把整条生成时长算作全景。
   Hook 3 优先拆为“触发特写 → 产品细节 → 结果特写”。逐项给出真实作用点、前后状态和可见证据。全景例外须在同一轮分镜确认中明确征得用户对具体段落的同意，在 wideApproval 记录其决定。仅有导演理由不能放行。不得把普通继续指令当作全景许可。
4. Hook 4 在 direction.json 的 `productScale` 填写 `dimensions`（型号、尺寸、单位及测量范围）、`source`（规格网址或 local: 实物资料）、`anchor`（同平面参照物和尺寸依据）、`comparison`（预期比例、画面对照与局限）。按相同方向比较，说明透视、安装角和遮挡。手指只辅助判断。区分实测、场景设定和估计值。逐镜在 realism.scale 记录所见。比对触发前、中、后帧，确认实际感应部位、安装方向和环境固定点。
5. Hook 5 逐帧核对触发是否先于响应、效果是否来自正确设备。比对机身、支架、接触阴影，以及遮挡前后的桌角、桌腿、柜门、门框和墙缝。局部伸缩、弯折、漂移或凭空消失须标时间码并排除。核对鞋袜、落脚、重心和接触受力。镜头靠近时周边参照物同步遵循透视规律。
6. Hook 6 核实型号、卖点、证据和使用条件。
7. Hook 7 复查画面、节奏、动效、声音和手机可读性。
8. Hook 8 按实际剪入画面复核零全景、特写清晰度、固定环境与产品比例。先静音看无字版，能否指出使用方法、什么触发、哪件设备响应、用户得到什么。再看成片和手机预览。动效只解释真实发生的事件，不可伪造发光、波束、界面、即时响应或功能。检查必要条件。程序核验记录是否齐全，实际比例和功能由导演复查。

例如 T300 要看到水实际到达正确的感应触点，再表现有依据的报警结果。T100 展示人经过感应区域和兼容灯亮起，稍后无活动再熄灯，交代 Hub、兼容灯及自动化设置。不同型号分别查证，不能把一款的触发方式套给另一款。

## 真实感与型号差异检查

真实感优先于镜头数量和夸张效果。开拍前列出同品牌相邻型号或可核实的现有使用方式。将共有功能和真正的升级分开，选择一个静音也有辨识度的动作证明购买价值。若没有同类 SKU，使用有来源的现有做法作为参照，不要虚构对手。没有同条件测试时，禁止生成旧款失效、具体响应时间或性能优劣的“实测”画面。

在 project.json 填写 comparison，示例见下。确认图片前，打开原图、每镜首尾帧和连续分镜，在 direction.json 的 realism 下按镜头逐项记录 scale（参照物与尺寸）、mounting（安装与朝向）、light（光源与阴影）、motion（动作因果）、continuity（服装、道具和轴线）、risk（回片需再看的问题）。另填 upgradeReview，说明哪个动作传达了差异以及它不能证明什么。任一项缺失先返工。检查脚本验证记录完整性与版本，视觉真实性需导演逐镜核对。

```json
{
  "comparison": {
    "baseline": "Tapo T100",
    "source": "https://www.tapo.com/en/product/smart-sensor/tapo-t100/v1/",
    "shared": "Motion-triggered lighting",
    "difference": "T150 supports presence sensing during quiet reading.",
    "proofShot": "read",
    "observable": "The reader keeps both hands on the book and the light stays on.",
    "limits": "Illustration only. No measured timeout or staged T100 failure."
  }
}
```

proofShot 需关联本项目 claims 中的真实镜头 ID。可用产品页或 local: 开头的本地证据记录。回片后逐项对照，优先检查人和灯谁先动作、机身与支架是否漂移、是否额外出现了不存在的光效。自然生活场景允许有细小不完美。不要把模拟画面当作实测。
