# Sample prompts (copy/paste)

Copy a recipe into an Agent session with `55aatts` installed. Keep the supplied
words, requested language and deliverables when adapting a recipe. See
[prompting best practices](prompting.md) for delivery and iteration.

## 中文产品说明

```text
用 55aatts 生成一段普通话产品演示旁白，保存为 product-intro.wav。
音色用 demo。
朗读指令用「像给第一次使用产品的人做示范。语速平稳，每句之间稍停。」
只朗读下面两句，完成后给我 WAV 路径和实际时长。

打开工作区，选择你想继续的项目。
项目准备好后，就可以开始新的对话。
```

## 同一段稿试听两个音色

```text
用 55aatts 把下面这段话各合成一次。
先用 demo，保存为 sample-demo.wav。
再用 demo-alt，保存为 sample-demo-alt.wav。
两段都用「用普通话清楚朗读，语速稍慢，语气平和。」
给出两个 WAV 和实际时长，方便我试听。

欢迎来到声音实验室。接下来，我们会用同一段文字比较两种音色。
```

## English tutorial narration

```text
Use 55aatts with voice demo to record the two sentences below.
Ask for clear conversational English, steady pacing and a short pause
between the sentences. Save the result as tutorial-en.wav and report
its measured duration.

Open the project and select the draft you want to edit.
When the preview is ready, play it once before you export.
```

## 上传参考录音生成自定义旁白

```text
用 55aatts 把下面的文稿合成为 custom-intro.wav。
我已获授权使用工作区的 reference.wav，请把它作为参考录音上传。
录音里的原话是「先打开项目，再查看最近编辑的草稿。」
新旁白内容是「欢迎回来。打开草稿，即可继续编辑。」
完成后给我任务 ID、WAV 路径和实际时长。
```

把参考录音原话交给 `--reference-text`。如果要指定新旁白的语速或语气，
用 `--instructions` 描述读法即可。两项选一项。

## 视频分镜和字幕

```text
用 55aatts 给一个三镜头短视频配音。每句对应一个镜头，按顺序合成。
每段都用 demo，指令统一为「自然讲解，语速平稳，句末短暂停顿。」
按原文输出三个 WAV，以 01.wav、02.wav、03.wav 命名。

镜头一。旁白「先打开项目，找到你想编辑的草稿。」
镜头二。旁白「加入旁白后，播放预览，检查声音和画面是否同步。」
镜头三。旁白「确认无误，再导出视频。」

两段之间各留 200 毫秒。用 WAV 的实际帧数计算三个镜头的起止时间，
输出一份 SRT，每个镜头一条字幕。字幕只写对应的旁白。
```

在 24 kHz 采样率下，200 毫秒等于 4,800 帧。如果前两段分别有
72,000 和 84,000 帧，第一段字幕覆盖 0.000–3.000 秒，第二段覆盖
3.200–6.700 秒，第三段从 6.900 秒开始。生成后用实际帧数重算。

## 在终端生成两份试听 WAV

在 `55aatts` 技能目录运行下列命令，使用 `audio` 分组的 55AA API 密钥。
两条请求串行执行，第二条在第一条成功后发出。

```bash
tts_sample_dir=$(mktemp -d) || exit 1
printf '%s\n' '打开项目，准备开始。' > "$tts_sample_dir/narration.txt"
delivery='用普通话自然地朗读。语速平稳，句尾稍停。'

python3 scripts/speak.py "$tts_sample_dir/narration.txt" \
  "$tts_sample_dir/demo.wav" --voice demo --instructions "$delivery" &&
python3 scripts/speak.py "$tts_sample_dir/narration.txt" \
  "$tts_sample_dir/demo-alt.wav" --voice demo-alt --instructions "$delivery"
```

脚本会打印每个任务的 ID、音频保存路径和实际时长。等待中断时，把任务
ID 填入下面的命令继续等待或取件。也可以在网关控制台的「任务日志」查看。

```bash
python3 scripts/speak.py --task-id "$task_id" "$tts_sample_dir/demo.wav"
```
