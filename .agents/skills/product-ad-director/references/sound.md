# 让声音接住画面

Start with [Music for product ads](../../../../docs/music.md). Use a recorded track licensed for free commercial advertising. Edit the excerpt and mix in code. Keep event effects separate and never synthesize the music bed. Save the track listing, terms, credit decision and file hashes with the project.

先静音看一遍，把必须靠声音传达的信息写下来。弹窗已经讲清信息时，在出现的那一帧给一次短提示音；先试听母片是否已经带同类声音。要去掉混在母片里的说话声，换成干净的现场声或分轨。把成片里的人声静音会一并损失音乐和环境声。

配音只补画面没讲清的利益点。把正式产品名和读法交给配音员。为一个意思写两条口语化读法，录两次不同重音的干声，靠自然停连选 take。台灯镜头可以试读 “A little light, right where you read.”，动作已经说明一切时可以整句删掉。品牌型号用品牌确认的发音表校对。试听时特别留意连读、句尾拖音、缩写读法和每个词同样重的合成感。

普通话按意群、英文按重音，拿实际录音落在画面上。读不完先缩文案。英文七到十个词可先预留约三秒，再按音频实测修订。给通知短音留出起音，允许一句话跨过切点落在产品特写。音乐选择可清楚辨认动作声音的编制，让节拍承托剪辑。手机扬声器播放时应听得清每个词且不会被提示音吓到。

`audio` 数组按角色添加可替换的音轨。例如下列录音从第 300 帧、即第 10 秒开始；成片在第 450 帧结束。render 按录音实际时长给音乐和环境声做平滑避让。缩短录音或提前入点可以解决超时。文件可来自已授权的配音员、用户选好的语音合成服务或自己录音。

```json
{"role":"vo","file":"audio/line-selected.wav","start":300,"gain":0.9}
```

无旁白版删掉 vo 条目，保留适合的 music、ambience 和 sfx。不要在用于合成的底轨中重复混入旧旁白。重新导出时复查背景音乐在话音结束后的恢复速度。
