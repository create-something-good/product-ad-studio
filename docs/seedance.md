# 从实景图到 Seedance 成片

Run the [first-use access check](approvals.md#first-use) before the first concept. `python -m studio setup new` checks local settings without calling Ark. Check the host's image editor separately.

**[用户逐步确认](approvals.md)**　卖点选择 → 创意 → 分镜 → 首尾帧和用量 → 原始回片与剪辑 → 产品事实 → Taste 审美 → 物理真实性与成片。每阶段等待明确确认。确认分镜后才生图，先看完整图片再确认付费生成。以下命令按阶段运行。

## 1. 组建工程

安装 requirements-demo.txt 中的 Pillow，准备 FFmpeg 和 ffprobe。密钥只通过环境变量 ARK_API_KEY 注入，ARK_MODEL 使用账户已开通、支持首尾帧的 Seedance 模型或接入点。生产工具直连火山方舟。执行以下命令后编辑 project.json。

```sh
python -m studio init work/item --product "Brand Model"
```

保留 production 为 seedance。每镜填写 id、frames、beat、action、camera、cut、check、prompt、first、last、take、file。例见 [T150 脚本与机位](../examples/t150/project.json)。示例不含客户照片和密钥。全片 450 帧，inFrame 按 30 fps 计。generateSeconds 可留剪辑余量。文件路径采用 takes/镜头名/版本.mp4。重拍时换 take 和 file，保留旧版本。

## 2. 准备图像

把实际拍摄的场景照片或实拍视频定帧放进 references/sources。核对拍摄环境、产品安装关系和可用权限。宣传场景图须标明出处和未验证之处。没有实景依据时先找图。仅有产品白底图时不能开始生成人物或环境。

以原图做图生图，锁定空间后生成首帧。再输入首帧和产品参考生成尾帧，保留机位和固定物，只改应该变化的部分。若计划移动镜头，按物理机位变化调整透视和遮挡。为关键中途状态添加 middle。输出为 16:9 JPEG 或 PNG，每张小于 15 MiB。首尾帧送入模型，middle 留给导演核对。

按每张图的实际文件名建立 references/lineage.json。下列为单条格式，首帧、尾帧及可选中间帧各写一条。用文件真实 SHA-256 替换示例值。可运行 `python -c "import hashlib,sys; print(hashlib.file_digest(open(sys.argv[1],'rb'),'sha256').hexdigest())" path/to/image.jpg` 取得摘要。

```json
{
  "references/context-first.jpg": {
    "source": "references/sources/office.jpg",
    "sourceKind": "scene-photo",
    "origin": "Original photo URL or local asset record",
    "sourceSha256": "actual source digest",
    "method": "image-to-image",
    "editTool": "imagegen",
    "editPrompt": "Keep the layout and lamp. Show the empty room at dusk.",
    "frameSha256": "actual output digest",
    "reviewed": true
  }
}
```

只有对照原图和编辑结果后才能填 reviewed。程序验证记录、文件摘要与请求一致性。它不能鉴定照片真伪、授权或构图质量。

## 3. 先看完整分镜

```sh
python -m studio keyframes work/item
```

打开 keyframes.jpg 和 storyboard.md。横向看每镜从起点到终点是否可信，纵向看相邻镜头能否接上。检查同一人物衣着、手势、受力方向、产品比例、光线变化的原因、机位和轴线。判断运动是否有助于理解卖点。若需要修改，重做相关图片，再生成整版。

把 review-template.json 复制为 direction.json，保留签名。填入 scene、story、camera 三项具体观察，并按[真实感与型号差异检查](approvals.md#真实感与型号差异检查)完成 comparison、realism 和 upgradeReview。画面、顺序、动作或运镜变更会使旧审查失效。单镜 generate 和整片 produce 提交都要经过检查。不要自动填通过。

## 4. 生成和恢复

```sh
python -m studio produce work/item
python -m studio produce work/item --submit --max-seconds 16
python -m studio produce work/item --resume
```

第一条不联网，显示本轮新增素材秒数。第二条会付费，16 是示例上限，按授权调整。每镜至少 4 秒，向上取整，价格由模型和平台决定。第三条永远不会新建付费任务。任务记录保存在 .ark/镜头名/版本。提交中断时先核对控制台，已受理则将 ID 写入 task.txt 再恢复，确定拒绝后才换版本。若只有部分镜头提交成功，再次预检并仅授权剩余用量。不要将任务 ID、签名 URL 或客户文件提交到 Git。

## 5. 以回片为准剪辑

先看回片并请用户确认，再决定最终切点。可用 edits 在同一条视频内切景别。下例对 342 帧的 1280×720 原片先用全景，接着按宽、高、左、上裁近，最后恢复全景。所有片段连续取材，合计必须等于该镜时长。

```json
{"edits":{"room":[{"frames":99},{"frames":117,"crop":[1024,576,80,42]},{"frames":126}]}}
```

Plan [two or three benefits and their motion cues](benefits-and-motion.md). Build transparent 1920×1080 layers under art and use the observed action frames to time effects. Choose [free commercial stock music](music.md), document the license and trim the recording. Check readability on mute and at phone size. Run `produce --resume` to composite locally. Layer and audio changes can reuse existing takes. Review build/ad.mp4, build/clean.mp4, build/contact.jpg and build/technical.json. Inspect six frames on each side of every cut and record changes in revisions.md. Package only permitted deliverables. Exclude keys, temporary links, caches and restricted source media.
