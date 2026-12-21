# 用户逐步确认

每一步展示当次素材，说明下一步会做什么，然后等待用户明确同意。只在收到肯定答复后，运行 `python -m studio confirm work/item 阶段名 --reply "用户本次确认的原话"`。不要代答、预填、批量批准或复用旧同意。用户要求修改时先修改，再次展示。对方只问问题、没有回复或说继续讨论，都不代表批准。记录只用于本机审计，不能独立鉴定回复人身份。

| 阶段 | 先展示 | 用户同意后开放 |
| --- | --- | --- |
| concept | 至少两条创意、开头两秒的吸引点、目标人群和购买理由 | 逐秒脚本和分镜 |
| storyboard | 逐镜时间、景别时长、全景理由、场景、动作、卖点依据、字幕、运镜及衔接 | 查找实景、图生图首尾帧及关键中间帧 |
| images | 整套图片与原图、尺寸来源和比例对照、导演检查、每条生成时长、模型、本轮总秒数和计费说明 | 仅本版本 Seedance 图生视频 |
| takes | 全部原始回片或逐镜视频预览、穿帮问题及取舍 | 剪辑、卖点标注、音效与审片版 |
| cut | 审片版、手机尺寸预览、消费者视角复盘及限制 | 导出本次确认的成片。发布或投放另需授权 |

按阶段使用 `python -m studio gate work/item storyboard` 等命令检查。每次调用外部图片工具之前必须运行 storyboard 检查，失败就停止。CLI 只能约束本仓库的调用路径，无法拦截外部工具本身。keyframes 会再次检查。单镜和整片付费提交都检查 images，导演审查无法替代用户确认。修改镜头内容需重新确认分镜，替换参考图、模型、take 或任务时长需重新确认图片及用量。修改成片需重新看片。恢复已付费视频可用 --resume，不得借此提交新任务。旧工程只读回放和本地复现保留兼容；新付费调用同样须经过检查。

## 怎样填写项目

- 新工程保留 stagedReview 为 true。在 project.json 中填写 creative，含 options 对象（至少两个方向）、choice（所选键）、hook 和 audienceGoal。先填 product、audience、benefit 和 evidence，然后记录 concept。
- Fill in scene, camera, prompt, first and last for each shot. Use [two or three core benefits](benefits-and-motion.md) in claims, with benefit, question, source, shot, proof, motion and limits. Mark extra evidence as supporting. Run plan and show the result. Use the shots needed to demonstrate those benefits. A single take can cover several beats.
- 填写 model 为实际使用的 ARK_MODEL。按 [生成流程](seedance.md) 完成关键帧、审查、离线 produce 用量预览。向用户同时展示图片、故事线及付费范围，获得 images 确认后再提交。
- 回片后看每条视频，向用户展示并等待 takes 确认。剪辑后以普通消费者的视角检查商品、问题、差异、记忆点及下一步行动。在 consumer-review.json 中填 product、problem、difference、recall、nextAction 和 build/technical.json 里的 sha256。同时完成[逐段审片表](inspection.md)。收到 cut 确认后运行 `python -m studio deliver work/item`，得到 delivery/approved.mp4。
- .approvals 只存本地。不要把聊天记录、个人信息、凭证、生成任务回执或客户素材推送到仓库。审核签名防止误用旧记录，不能证明素材本身真实。

## 景别与实物比例

1. 创意阶段就为每个卖点寻找实景近景或微距。用动作、接触和结果说明用途。只为必要的空间关系或人物动线保留短全景，时长按本片需要决定。
2. 新分镜在各 shot 的 `framing` 数组里按剪入顺序填写分段。每段的 `frames` 为正整数，总和等于该镜帧数。`scale` 选 wide、medium、close 或 macro。`detail` 写可见证据，wide 另填 `wideReason` 说明近景交代不了什么。运行 plan 展示各景别秒数和切换点。按最终时间线计时，不能把整条生成时长算作全景。
3. 在 direction.json 的 `productScale` 填写 `dimensions`（型号、尺寸、单位及测量范围）、`source`（规格网址或 local: 实物资料）、`anchor`（同平面参照物和尺寸依据）、`comparison`（预期比例、画面对照与局限）。缺少数据时注明未知并用带标尺的实物参考，不能编造尺寸。按相同方向比较，说明透视、安装角和遮挡。手指仅供辅助判断。区分实测、场景设定和估计值。逐镜在 realism.scale 记录所见，不能从远景灯具直接反推前景尺寸。
4. 回片逐帧比对机身、支架、接触阴影与固定环境。核对室内外鞋袜、落脚、重心转移和接触后受力。明显失真先返工。镜头靠近时周边参照物应当同步遵循透视规律。
5. 成片按剪入画面复核景别分配、跨镜比例和手机尺寸下的可读性。动效不得遮挡证据。程序核验记录是否齐全，实际比例由导演看图和看回片判断。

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
