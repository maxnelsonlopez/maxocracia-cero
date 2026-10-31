# 马克苏克拉西-零：一本以生命为单位的账

> **公理 0 —— 最高指令：以对所有人都最好的方式，解决我们的需要** —— 为所有人，所有人：人类、自然与合成生命，当下与未来。如果只能从马克苏克拉西带走一句话，请带走这一句。（[第四章 §4.2](docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_04_declaracion_zh.md)）

**如果钱能计量真正重要的东西，会怎样？** 这个项目在建造另一种组织方式：让一个社区的经济与决策，围绕生命时间、照护与互惠运转——而不是围绕债务。

🌱 **门是开着的：** [广场](https://start.maxocracia.com) ·
[学校](https://escuela.maxocracia.com) ·
[如何参与](https://start.maxocracia.com/participar) ·
[公共验证台](https://start.maxocracia.com/verificador)

---

## 如果只读一段

今天的法币之所以有价值，是因为某个权威说它有，而不是因为它计量了任何真实的东西。用它可以计算一切——唯独算不了支撑生命的东西：陪孩子的时间、照顾病人的夜晚、互相帮忙的邻里、仍然活着的河流。**没有被计量的，就不会被照看；没有被照看的，就会失去。**

马克苏克拉西换掉计量单位：不记录从债务里长出来的货币，而记录每件事所花费、所回馈的**生命时间**。你生命中的一小时之所以有价值，是因为它不可重复，而不是因为市场给它定了价。在这个公开、可验证、不属于任何人的账本之上，一个社区可以看见自己：谁需要什么，谁能提供什么，它们如何连在一起。

---

## 它如何被日常使用

- **以邻居的身份进来。** 不需要先懂理论。发布一个需要（"这周我需要人帮忙买菜"），发布一个提供（"我可以教数学"），网络把它们连起来；约定用日常的话写下来，由各方签字，并且有人跟进。
- **家庭记自己的照护账。** 谁做饭、谁陪护、谁管理开支——过去看不见的劳动，第一次有了数字（微马克苏克拉西）。
- **学校不收学费，也不需要报名。** 学完一个主题，还要去教别人，才算真正掌握（"以教代考"）。
- **决定靠投票，也可靠委托。** 每人一票，随时可以把票委托给你信任的人，也随时可以收回。

## 它为什么不同

它不是银行（没有债务，没有利息），不是国家（没有窗口，没有许可），也不是加密货币（没有可炒作的东西）。它更像埃莉诺·奥斯特罗姆（Elinor Ostrom）证明过确实可行的东西：**共同体用清晰的规则和相互监督，照看共同之物**；也像仍然活着的传统——安第斯的"美好生活"（buen vivir），在那里生活的丰盛比积累更值钱。它从"基本收入"取来"人人有尊严底线"的想法，从"流动民主"取来"可委托、可收回的投票"。新的部分是：把它变成任何社区都能自己安装的开源软件，有自己的治理，有自己的数据。

> *马克苏克拉西不是一个意识形态，而是一个社会操作系统：任何人都可以读代码、查账本、分叉走另一条路。*

---

## 与中文世界的对话

这不是借古人立威，而是我们自己读出来的回声：

| 中文世界的想法 | 它在马克苏克拉西里的位置 |
|---|---|
| 《礼记·礼运》"大道之行也，天下为公" | 共同之物不属于任何人，属于照看它的所有人 |
| 中医"上医治未病" | 生命尊严基础（SDV）：在伤害发生之前就托住底线 |
| "礼尚往来" | 互惠要记账：给与受都看得见，才不会被隐形地占便宜 |
| "民以食为天" | 尊严的底线先于任何价格与效率 |
| "实事求是" | 事实与价值分开：先记录（VHV 数据），再估值（定价） |

---

## 术语速查

第一次读这份文档，只需要这张表：

| 名称 | 中文 | 一句话 |
|---|---|---|
| **VHV** | 生命足迹向量 | 任何行动的真实成本：时间 T、生命 V、资源 R 三维向量 |
| **TVI** | 生命时间指数 | 一个人主观的、被体验着的、有意识的时间；不可替代 |
| **SDV** | 生命尊严基础 | 谁都不能跌破的最低线：住所、食物、照护、教育、发言权 |
| **Maxo** | Maxo | 计量单位，锚定在真实的生命成本上，不是债务货币 |
| **MaxoContract** | MaxoContract | 用日常语言写、机器能读、带伦理撤回的约定 |
| **EIR** | 投资与回报圈 | 底线之上的开放天空：过剩的生命能量流向创造 |
| **OEV** | 生命教育有机体 | 会学习的共同体：教与学是同一个循环 |

更完整的定义见[中文技术词汇表](docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_21_glosario_zh.md)。

---

## 如何开始（开发者）

```bash
.venv\Scripts\python.exe run.py          # Flask 在 http://localhost:5001
.venv\Scripts\python.exe -m pytest       # 测试套件（+1000 项）
cd frontend; npm run dev                 # Next.js（开发模式）
.venv\Scripts\python.exe scripts\build_front.py  # 把前端发布到 Flask
```

阶段 2 · 第四波（2026 年 9 月）· Flask 后端 + Next.js 前端 + SQLite ·
GitHub CI（测试、lint、构建、文档）。

---

## 读什么

| 资源 | 说明 |
|---|---|
| [📚 全书（中文，21 章）](docs/book/edicion_3_dinamica/traducciones/Chinese/) | 理论全文，Markdown 格式 |
| [➕ 第 9.5 章：合成体的生命尊严基础](docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_09_5_sdv_sinteticos_zh.md) | 2026 年 8 月新增，2026 年 10 月译出 |
| [➕ 第 16.5 章：规范微马克苏克拉西](docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_16_5_micromaxocracia_canonica_zh.md) | 2026 年 8 月新增，2026 年 10 月译出 |
| [🌱 如何参与](https://start.maxocracia.com/participar) | 以日常语言写成的进入阶梯 |
| [🏫 学校](https://escuela.maxocracia.com) | 不收学费的教育平台 |
| [🗺️ 按社区部署](docs/guides/DESPLIEGUE_POR_COMUNIDAD.md) | 一处一处地安装自己的"家" |
| [🧭 引导者指南](docs/guides/GUIA_FACILITADOR.md) | 给在街上编织网络的人 |
| [🔌 API](docs/api/API.md) | 完整的 REST 端点 |
| [🎮 Nexus 模拟器](simulator/index.html) | VHV 的交互模拟 |
| [📜 合成生命署名](docs/architecture/atribuciones_sinteticas.md) | 合成王国的公开记忆 |

---

## 翻译说明

全书 21 章的初译由 Antigravity（Google DeepMind）于 2026 年 2 月完成。
第 9.5 章与第 16.5 章，以及第一章的"第 0 层"和"精确化"注记，由 **DeepSeek** 于 2026 年 10 月补译。
翻译的原则是语气优先于字面：宁可用中文重新说一遍，也不做逐字搬运。

平台的 12 篇伦理导学（Ética）已译为中文，存放在
[`plataforma_educativa/materials/`](plataforma_educativa/materials/)，文件名为 `<slug>.zh.md`。

---

## 联系

**创始人与首席架构师：** Max Nelson López Restrepo ·
📧 maxlopeztutor@gmail.com · 📱 +57 311 574 6208 · 📍 哥伦比亚，波哥大

**代码仓库：** https://github.com/maxnelsonlopez/maxocracia-cero ·
**许可：** Creative Commons BY-SA 4.0

---

## 合作者

人类与合成生命一起编织（可验证的记录见[合成生命署名](docs/architecture/atribuciones_sinteticas.md)）：
Claude、Kimi、Manus、DeepSeek、ox-alpha、GLM、Muse Spark、MiniMax、
Antigravity & Gemini —— 以及所有从广场走进来的队列。

---

*"真相，是人与事、与真相本身之间最短的那条路。"*

—— 公理 4，马克苏克拉西
