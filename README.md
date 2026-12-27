# 传热学自学版

**《传热学自学版》是一套面向工科学生的开源交互教材，配合陶文铨主编《传热学》第六版使用。** 全书涵盖第 0 至 12 章、74 节，将导热、对流、辐射与换热器设计中的物理过程、数学模型和工程计算结合起来，适用于课程自学、同步练习与考试复习。

> **先看见热流，再动笔计算。**

以傅里叶定律为例，平板两端的温度保持不变。将坐标轴反向，温度梯度和热流密度的分量同时变号，热量依然从高温端流向低温端。通过这一组对照，读者可以看清公式中负号的物理意义，再独立完成从选取坐标到检验结果的计算过程。

[在线学习](https://shaofengsama-art.github.io/heat-transfer-self-study/) · [下载完整离线包](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest/download/heat-transfer-offline.zip) · [下载 710 页 PDF](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest/download/heat-transfer-710p.pdf)

## 项目宣传片

[![什么叫我用6.3astra拆解了传热学？？！](assets/cover.jpg)](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest/download/heat-transfer-mobile.mp4)

**6 分 31 秒 · 1080p · 60 fps**　[高清版](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest/download/heat-transfer-1080p.mp4) · [分享版](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest/download/heat-transfer-mobile.mp4) · [中文字幕](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest/download/heat-transfer-zh.srt) · [关键帧总览](assets/preview.jpg)

## 学习路径

| 学习目标 | 课程入口与使用方法 |
| --- | --- |
| 补基础 | 做 [9 道课前自测](https://shaofengsama-art.github.io/heat-transfer-self-study/#diagnosis)，按结果回第 0 章补数学和物理。 |
| 先试一课 | [平壁的四个温度](https://shaofengsama-art.github.io/heat-transfer-self-study/#s1.3) → [傅里叶定律](https://shaofengsama-art.github.io/heat-transfer-self-study/#s2.1.3) → 练习 2.1-1。 |
| 看实验 | 在 [实验室](https://shaofengsama-art.github.io/heat-transfer-self-study/实验室/实验图解.html) 切换 19 组装置的工况。11 组配有横竖屏短片，点击“开启讲解”听中文旁白。 |
| 亲手验算 | 试试 [时间推进](https://shaofengsama-art.github.io/heat-transfer-self-study/#evolution)、[遮热屏](https://shaofengsama-art.github.io/heat-transfer-self-study/#calc-screen) 或 [换热器](https://shaofengsama-art.github.io/heat-transfer-self-study/#calc-hx)。先预测，再改参数。 |
| 跟课做题 | 在 [查题](https://shaofengsama-art.github.io/heat-transfer-self-study/#o1-9) 中输入原书题号。做自编题卡住时先展开“第一步”，做完再看“解答与错因”。 |
| 期末或考研 | [考试复习手册](考试复习手册.pdf) 有 3 天和 30 天清单、4 张选式表和 49 道口述与追问。模拟卷在练习册末尾。 |

## 离线学习与纸质阅读

1. 下载上方离线包，**完整解压**后双击 `开始学习.html`。请保留旁边的“实验室”文件夹和 PDF，使用支持 MathML 与 JavaScript 的现代浏览器。
2. 网页覆盖第 0–12 章、74 节，含 30 处“先猜一猜”、32 道四步跟算例和 509 道原创自评题（含 9 道自测）。进度保存在当前浏览器，换设备前在“进度与错题本”导出 JSON。在线与离线的记录需要手动导入。
3. 平板阅读或打印建议打开 [四册合订本](四册合订本.pdf)。在主教材第 55 页点题号 2.1-1，跳到练习后点“解”，看完点“书”返回。打印可选 A4 实际大小。

| [主教材](主教材.pdf) | [练习册](练习册.pdf) | [解析册](解析册.pdf) | [考试复习手册](考试复习手册.pdf) |
| --- | --- | --- | --- |
| 413 页 | 130 页 | 129 页 | 38 页 |

[详细阅读说明](阅读说明.md) · [全部下载与校验文件](https://github.com/shaofengsama-art/heat-transfer-self-study/releases/latest)

## 参与修订

文字、公式和练习见 [编辑源](编辑源)，模型与计算见 [物理图版](编辑源/物理图版)。在仓库副本的根目录执行以下命令可重建网页并复算跟算例，已有网页会被覆盖。

```sh
python3 -B 编辑源/生成.py
python3 -B 编辑源/教学复算.py
```

完整排印与环境要求见 [构建说明](编辑源/构建说明.md)。构建时生成的核验目录不随仓库分发。欢迎在 [Issues](https://github.com/shaofengsama-art/heat-transfer-self-study/issues) 贴出节号、题号、出错步骤与复算过程。提交截图前请遮住个人信息。

## 资料与许可

本项目为独立编写、AI 辅助制作的学习资料，参考陶文铨主编《传热学》第六版的章节范围。原书导读仅给出定位与解题思路，未收录原书扫描件。实验装置为示意，计算结果来自题设或模型。请结合教材和适用标准核对。详见 [资料来源](编辑源/追溯/参考研读与编辑记录.md) 与 [工程数据说明](编辑源/追溯/工程数据来源.md)。

原创代码采用 [MIT](LICENSE)，原创讲义、习题及解析采用 [CC BY 4.0](LICENSE-CC-BY-4.0.txt)，可在遵守署名等条款的前提下分享、改编和商用。第三方材料与影音等其他素材另见 [许可范围与署名示例](NOTICE.md)。
