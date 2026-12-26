# OhMyCatch 1.8.0 商店媒体

本组用于 iPhone 的 en-US 与 zh-Hans 商店页。每种语言有 8 张截图、2 个尺寸和 1 条独立预览视频。截图的展示顺序以 screenshots/manifest.json 下各个 wells 的 files.position 为准。previews 下的 review.gif 仅供内部审片。

## 画面来源

iPhone 17 Pro，iOS 27，Release 148 工作区构建。构建对应 9959d8a115c2329e4df628ac41a466403ea02b39，本地二进制和 JS 包的摘要见 manifest.inputs。模拟器系统状态栏固定 9:41。截图经真机边框蒙版合成，App 内部界面未重绘。实际发行包和本地模拟器签名不同。

本地样本有 12 种鱼、17 条记录。示例中的虹鳟有 2 条记录，最近一条长 43.5 厘米、重 970 克。旧金山湾展示应用内现有钓点，位置使用模拟器提供的地理坐标。多伦多港展示带地点的示例渔获，以便演示回看地图与渔获详情。两地只用于展示不同功能，不构成具体水域、物种或季节的垂钓建议。

复用 1.7 版本的 lakeside-background-imagegen.png 和 Apple Design Resources 的 iPhone 17 Pro Deep Blue 竖版边框。本组没有新生成的画作或合成的用户界面。外框标题为商店宣传文案。实际图鉴、鱼缸和鱼类绘图由应用渲染。

## 视频

两条 App Preview 使用 simctl 录下的原生画面。剪辑从旧金山湾的钓点切到多伦多的渔获标记，再从 Dave 和水族馆进入虹鳟鱼缸、图鉴、渔获列表与详情。开头的两个地图镜头取自不同模拟位置。各段按原速剪辑，隐藏不同操作之间的加载等待。未插入额外界面或外设边框。视频 H.264 886×1920，30 fps，450 帧，15.0 秒，AAC 立体声静音。每段的原始录屏校验值、按 30 fps 抽样后的起始帧和采用的帧数见 manifest.previews[].clips。
