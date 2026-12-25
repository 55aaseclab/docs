# Sample prompts

## Mixed-library acceptance video

Copy this prompt into a Paseo workspace.

> 用 55aavideogen 做一支 28–35 秒、1920×1080、30 fps 的中文讲解视频，
> 主题是「AI 渲染队列如何把视频任务送到执行器」。用同一个任务贯穿全片，
> 做四个镜头。
>
> 1. Three.js 用低多边形节点和缓慢的镜头移动，展示输入、队列和执行器。
>    让观众先看清三者的关系。
> 2. Matter.js 做三个任务块依次进入两个执行槽，第三个在队列等候。
>    固定步长预计算运动，跳帧时位置和角度应一致。
> 3. 做一个标明「模拟界面」的 SaaS 控制台，演示同一个任务从
>    Queued 到 Rendering 再到 Done。用 GSAP 做状态切换和重点提示。
> 4. 用 ECharts 做两组等待时间对比，48 秒与 19 秒，明确标「示例数据」。
>    结尾解释这是单个演示场景，标出对比单位「秒」。
>
> 用 55aatts 的内置音色生成自然普通话旁白，逐句用实测 WAV 时长对齐中文
> 字幕。字幕只显示实际旁白。用安装好的本地 JS 库，输出成片 MP4、UTF-8
> SRT、可编辑 HyperFrames 源文件和画面检查截图。检查转场、图表数值和最后
> 一句旁白。用 FFmpeg 和 FFprobe 验证文件并报告路径、分辨率、时长和音轨。

## English launch walkthrough

> Use 55aavideogen to make a 20-second English onboarding clip for the
> supplied developer dashboard. Show one useful flow from input to result.
> Use GSAP for framing and highlights, 55aatts for the narration, and
> measured cue times for captions. Deliver MP4, SRT, and editable source.

## Team briefing

> 用 55aavideogen 将提供的周报做成 25–35 秒中文内部简报。开头写出待决策
> 的事项，用 ECharts 展示周报中最关键的一组指标并写清单位和周期。结尾用
> 一句话说明下一步。输出 MP4、SRT 和图表数据。
