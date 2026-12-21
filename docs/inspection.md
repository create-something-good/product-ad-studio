# 从分镜到交付的逐段审片

## 设计可连续拍出的动作

1. 实拍环境决定空间，官方安装照决定支架、朝向、尺寸和接触阴影。保留来源及使用范围。以实景图编辑首帧，再以首帧编辑尾帧。人物、机位、家具和安装点一致。需要时补接触帧。机身必须在 Seedance 原始回片中随场景生成。缺失或变形就重选或重拍，禁止后贴机身、冻结局部墙面或用光效遮挡。
2. 按身体动作找切点。以落座为例，进门后沿同一方向走向沙发，转身屈膝，坐垫受力，身体坐稳，视线落向书页。前镜在屈膝时切出，后镜从同一动作阶段接入。若没有重叠动作，补拍过渡段。坐稳后再出现存在检测提示。关掉字幕和声音，复看观众能否看懂变化。
3. 物体匹配剪接先比对两边轮廓中心、宽高、朝向和接触边。必要时微调整幅裁切，无法匹配就换素材或切法。不得单独缩放机身。最后一页默认保持定版，保留独立官方 Logo、品牌加型号及必要条件。可用授权产品图做平面尾卡。自然推镜留给前面的实景特写。
4. 在 project.json 中用 displayName 指定审定商品名，例如 Tapo T150。未指定时沿用 product。分镜确认会绑定该名称。

## 审片操作

在仓库根目录执行以下命令，把 work/item 换成工程路径。

    python -m studio audit work/item

复制生成的 inspection.template.json 为同目录的 inspection.json，逐项填写。命令只刷新模板，不覆盖审片记录。每段按 30 fps 从第 0 帧起算，含 start，不含 endExclusive。同一镜头的多个剪辑段分别核查。对照实际回片和 build/ad.mp4，检查整段及每个切点前后各六帧。

| 字段 | 填写依据 |
| --- | --- |
| visibility | 实景机身用 inScene，包括远景背景。纯图形产品用 graphic。没有产品用 absent。混合段只要出现实景机身就用 inScene |
| observation | 记录动作、光源和功能结果的帧号。无产品时说明画面内容 |
| connection | 与前镜的动作、构图或声音如何衔接。首段写开场动机 |
| scale | 填实际剪入的 wide、medium、close 或 macro。按实际切点分段。全景必须落在分镜明确获准的帧区间内。旧片获准的全景改成特写后填实际景别 |
| pacing | 正常速度下记录起手、接触、承重、释放或反应。写明可疑停顿与修正帧。静物镜头说明停留用途 |
| surroundings | 对照遮挡前后固定物的边缘、交点及支撑关系。无机身的片段也要检查。纯图形段检查背景与版面稳定性 |
| overlayCheck | 写出图层时机、避让手和作用点的结果，以及对应音效同步情况。无图层则说明画面独立传达了什么 |
| anchor | inScene 必填。列出墙缝、安装面纹理等稳定参照。移动产品记录握持点或支撑关系 |
| positionScale | inScene 必填。扣除整幅运镜后比较相对位置、宽高和比例，记录异常帧。缺少可靠参照时注明无法验证 |
| shapeDetails | inScene 必填。放大检查支架、外壳、透镜、接触阴影及遮挡前后细节。中心稳定也可能发生局部变形 |
| provenance | inScene 必填。写出安装参考、原始 take 和选用区间，核实原片已有机身 |
| endCard | logoSource 填官方资产来源，displayName 填实际显示文字，conditions 填附件要求或无需限定的依据，motion 填定版检查结果或获批的运动安排 |

逐段及片尾分别填写布尔值 passed。发现问题或无法验证时保持 false，记录帧号和原因，返工后重新验证。审片人负责实际观看与判断。程序只校验记录覆盖、必填内容、通过状态、名称和视频摘要，无法识别虚假记录或自动判断画面质量。

按模板顺序填写顶层 benefitProof，每个核心卖点一行。保留 benefit 原文。在成片第 0 至 449 帧内记录 triggerFrame 和 resultFrame，允许跨镜，结果不得先于触发。静态细节可把首次完整展示的同一帧填入两栏。visualProof 写无字画面中能看见的依据，phoneCheck 写手机静音预览的实际观察。示例取自一条虚构的安装演示。

```json
{
  "benefit": "Tool-free mounting",
  "triggerFrame": 152,
  "resultFrame": 182,
  "visualProof": "The foot touches the wall before the fingers let go. It stays fixed after release.",
  "phoneCheck": "The hand clears the pad before the check mark appears."
}
```

展示前运行只读预检。命令输出填报的实际景别时长，检查本版视频摘要和记录完整性。它不判断画面质量，不替代用户确认。

    python -m studio audit work/item --check

另填 [consumer-review.json](approvals.md)。展示本版并获得明确确认后，依次运行以下命令，替换引号内的用户原话。

    python -m studio confirm work/item cut --reply "用户对本版的明确回复"
    python -m studio deliver work/item

换片后重新生成模板并复查。已有确认按原摘要读取。新确认和重新确认 cut 均需要上述字段，旧表可对照新模板补查。复核已有素材无需自动重提付费任务。
