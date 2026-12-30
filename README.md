<div align="center">

# 桌面抽焊烟机 · Extractor Fan

**V2 涡轮侧排版** · 3D 打印外壳 · 可抽换 10 mm 滤棉

**[从零复刻教程](https://yuhuang007.github.io/Extractor-fan/)** · [下载 V2 打印包](V2/V2-fit.zip) · [Blender 工程](V2/V2.blend)

<img src="web/readme-views.webp" alt="V2 正面和背面的正交视图。左图是圆形进风格栅和可拆半罩，右图是调压圆孔、指示灯窗和内嵌螺丝。" width="960">

</div>

## 从这里开始

1. 按[清单](https://yuhuang007.github.io/Extractor-fan/#parts)核对风机、开关和两块电路板的尺寸。先打印[试片](V2/test/)验证配合，再打印[六件 V2 STL](V2/STL/)。
2. 观看 [33 秒装配动画](V2/Assembly.mp4)，约第 **11 秒**是爆炸图。在 [Blender 工程](V2/V2.blend)中打开第 **130 帧**，可旋转查看每一层。
3. 对照[图文教程](https://yuhuang007.github.io/Extractor-fan/#assembly)干装，确认滤棉滑动、风机侧排密封、USB-C、指示灯和调压孔。已有上一版 V2 机身，只需要换打 [03 背盖](V2/STL/03_Back.stl)。

## V2 设计

| 部位 | 规格 |
| --- | --- |
| 机身 | 136 × 110 × 55.4 mm，不含拉手、半罩和拨柄 |
| 风路 | 正面 Ø76.4 mm 进风，经过滤棉和 Ø66 mm 风机座，从左侧排出 |
| 滤棉 | 78 × 78 × 10 mm，从大张软滤棉裁切，八个卡口固定 |
| 风罩 | 半圆弧罩，可从顶部滑出。主壳滑槽内凹，可将进风面贴平台打印 |
| 背盖 | 8.2 × 6.6 mm 指示灯窗、Ø7 mm 调压孔、四个 Ø5.8 × 1.1 mm 螺丝头沉孔 |
| 固定件 | M2.5 × 6 薄头螺丝和热嵌六角螺母各四个 |

<details>
<summary>查看中文标注爆炸图</summary>

![V2 装配爆炸图](V2/assembly.png)

</details>

## 文件索引

| 路径 | 内容 |
| --- | --- |
| [`V2/STL/`](V2/STL/) · [`V2/test/`](V2/test/) | 六件正式打印件和五件对孔、滑轨、螺母试片 |
| [`V2/`](V2/) | Blender、动画、装配图、网格数据和[重建说明](V2/装配说明.md) |
| [`retrofit/`](retrofit/) | 用 Ø8 mm 底座孔定位的轴流风扇改版、历史打印件和建模脚本 |
| [`Fume_extractor.3mf`](Fume_extractor.3mf) | Thomas 的原始设计与切片资料 |
| [`index.html`](index.html) · [`web/`](web/) | 静态教程及素材。下载整个仓库后打开 `index.html` 可离线浏览 |

**验证范围**：CAD 已检查装配干涉、抽拉和风道截面。滤烟效率、气密性、温升和电气匹配待实测。原 0.5 A 开关不能直接切换单节电池主回路。先按[教程的通电检查](https://yuhuang007.github.io/Extractor-fan/#test)确认电源和实际模块的工作范围，并保留工作台通风。

原设计 **Thomas**，本仓库记录轴流版与涡轮侧排版的改动。见[来源及 CC BY-NC-SA 许可说明](LICENSE.md)。
