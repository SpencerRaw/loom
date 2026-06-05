> 🌐 [English](README.md) | **中文**

# 念念 NianNian 🧵🌍

**专为老年人设计的AI世界模型**——用手机对准一张记忆，走进一个记得你的世界。

## 这是什么？

念念把一张照片变成一个可以探索的、活生生的世界——为65岁以上人群从头设计。不需要VR头显。不需要手柄。没有时间压力。只有你的手机、你的声音，和一个认识你的世界。

**三种模式：**
- 📸 **照片→世界**：拍一张照，走进生成的3D场景
- 🌿 **预设世界**：禅意庭院、怀旧老街、雨声咖啡馆
- 🕊️ **轻游戏**：点一下喂鱼、划一下换季——没有失败

每个世界都记得你。你取名的知更鸟会回来。你种的花园在生长。已故爱妻最喜欢的颜色，在她生日那天的天空中出现。

## 快速开始

```bash
git clone https://github.com/SpencerRaw/niannian.git
cd niannian
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## 项目结构

```
niannian/
├── PLAN.md                   # 产品计划与架构设计
├── README.md / README.zh-CN.md
├── requirements.txt
├── app/
│   └── streamlit_app.py      # 交互原型（三种模式演示）
├── src/loom/
│   ├── world_engine.py       # 程序化世界生成
│   ├── scenes.py             # 预设场景库
│   ├── interaction.py        # 触控/语音交互模型
│   └── memory_layer.py       # 记得你的世界
└── data/                     # 场景数据、生成预设
```

## 设计原则

| 原则 | 实现 |
|------|------|
| 无时间压力 | 无计时器、无失败状态 |
| 熟悉的审美 | 温暖、自然、怀旧——绝不科幻 |
| 大触控区域 | 最小72pt，为关节炎手指调优 |
| 语音优先 | 完全免提模式 |
| 记忆触发 | AI将个人记忆编织进每个世界 |

## 许可证

MIT — 详见 [LICENSE](LICENSE)

---

*会记住你的世界。*
