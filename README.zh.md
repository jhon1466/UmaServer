<div align="center">

<img src="umaps-app/public/icon.png" alt="UmaServer" width="140" />

# UmaServer

**《赛马娘 Pretty Derby》（国际服 Global & 日服 JP）本地私服与 UmaPS 桌面管理面板**

[![Release](https://img.shields.io/github/v/release/jhon1466/UmaServer?style=plastic&color=ec4899&label=release)](https://github.com/jhon1466/UmaServer/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/jhon1466/UmaServer/total?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/releases)
[![Last commit](https://img.shields.io/github/last-commit/jhon1466/UmaServer?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/commits)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=plastic&logo=python&logoColor=white)
![Tauri](https://img.shields.io/badge/Tauri-2-24C8DB?style=plastic&logo=tauri&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=plastic)
![Steam](https://img.shields.io/badge/Steam-Global%20%7C%20JP-1b2838?style=plastic&logo=steam&logoColor=white)

<a href="https://github.com/jhon1466/UmaServer/releases/latest"><img src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD%20UmaPS-ec4899?style=plastic&logo=github&logoColor=white" alt="下载 UmaPS" /></a>
<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/%E5%8A%A0%E5%85%A5%20Discord-5865F2?style=plastic&logo=discord&logoColor=white" alt="Discord" /></a>
<a href="https://ko-fi.com/jhon1466"><img src="https://img.shields.io/badge/%E5%9C%A8%20Ko--fi%20%E6%94%AF%E6%8C%81%E6%88%91-FF5E5B?style=plastic&logo=ko-fi&logoColor=white" alt="在 Ko-fi 支持我" /></a>

[Español](README.md) · [English](README.en.md) · **简体中文** · [日本語](README.ja.md)

国际服 Global（`https://127.0.0.1:8443` · 管理面板 `8189`）· 日服 JP（`https://127.0.0.1:8444` · 管理面板 `8190`）

</div>

---

## 社区交流

<div align="center">

<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/Discord-%E5%8A%A0%E5%85%A5%20Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=404EED" alt="Discord" height="40" /></a>

遇到安装问题、Bug 反馈或功能建议？欢迎加入 **Discord 服务器**获取最新更新与帮助。

</div>

---

## 游戏内支持的功能

UmaServer 在 Windows 本地完整模拟 *Umamusume: Pretty Derby*（**Steam 国际服**与**日服**）服务器，内置 Rust 赛程模拟引擎，并可通过 UmaPS 面板自由管理账号、卡池与活动。

### 育成模式（Career / Single Mode）
- **支持 15 个育成剧本**（按区服与本地 `master.mdb`）：URA Finale、青春杯（Unity Cup）、巅峰杯（Trackblazer）、偶像杯（Grand Live）、女神杯（Grand Masters）、凯旋门（Project L'Arc）、U.A.F.、大丰食祭（Great Food Festival）、机甲杯（Mecha）、传奇杯（The Twinkle Legends）、无人岛（Design Your Island）、温泉（Yukoma Hot Springs）、Beyond Dreams、Festa 与 Ramen。
- **Rust 比赛模拟引擎**（`race_exact_rs` / `race_engine_rs`）：自动从你的 Steam 游戏目录提取真实赛道与跑道数据。
- **完整育成机制**：剧本事件、隐藏事件、友人卡、技能灵感、技能进化（JP）、因子继承、称号/名号以及殿堂马娘保存。

### 竞技场与赛事模式
- **竞技场（Team Trials）**：编队、阶级升降、胜利宝箱、对手生成，并完整支持比赛道具（芭菲、晴天/雨天娃娃、内/外闸抽签球）。
- **冠军集会（Champions Meeting）**：支持预选/复赛/决赛全阶段、面板阶段时钟控制与自定义对手池。
- **英雄联赛（League of Heroes）**：支持多轮比赛、道具与积分结算。
- **每日赛事、每日传奇赛、传奇赛（Legend Races）**。
- **练习赛（Practice Race）、房间赛（Room Match）与主线剧情赛**。

### 活动与日常玩法
- **剧情活动（Story Events）**、**爱丽速子因子研究（Factor Research）**、**训练员能力测试（Training Challenge）**、**挑战赛（Challenge Match）**、**团队建设（Team Building）**、**移籍请求（Transfer）**、**散步活动（Campaign Walking）**、**地图活动（Map Events）**、**登录奖励**与**任务系统**。
- **日期同步与活动排期**（`date_sync` / `event_schedule`）：可随时重温往期活动、商店与主页主题。

### 抽卡、商店与收藏
- **卡池 / 抽卡（Gacha）**：读取 `master.mdb` 真实卡池、扩展常驻池、井（天井）兑换、抽卡记录、自定义概率（`gacha_odds.json`）以及自定义卡池列表（`banner_lineup`）。
- **角色与支援卡**：升星、觉醒/才能开花、突破（Limit Break）、羁绊与剧情图鉴、礼物箱、道具商店与宝石商店。
- **自定义支援卡与资源包**（`custom_support` / `.umapack`）。
- **演唱会剧场（Live Theater）、点唱机（Jukebox）、剧情、图鉴、社团与好友**。

### UmaPS 桌面端与管理面板（`umaps-app`）
- **一键安装与启动**：自动配置 Python 虚拟环境、TLS 证书、Rust 模拟引擎、赛道资源提取、**Hachimi Edge** 以及 `hachimi_redirect.dll`。
- **Steam 更新自动同步**：检测到 Steam 更新游戏主程序时，自动备份私服 `SaveData.db`，临时放行官方下载最新 `master.mdb` 与资源后自动恢复存档并重新开启重定向。
- **完整账号管理**：修改宝石、金币、道具、角色、支援卡、殿堂马娘、训练员资料，支持存档导出/导入。
- **测试与沙盒开关（`client_config.json`）**：强制 SSR 概率、训练失败率、属性/羁绊/灵感倍率、TP/RP 恢复速度与 `servertime` 时间控制。

---

## 环境要求

- **Windows 10 或 11**。
- 已通过 **Steam** 安装 **Umamusume: Pretty Derby**（国际服或日服），且至少运行过一次以生成 `Persistent/master/master.mdb`。
- **Python 3.11+** 及网络连接（首次安装依赖与 Hachimi Edge 时需要）。

---

## 快速开始

1. 前往 [Releases](https://github.com/jhon1466/UmaServer/releases/latest) 下载并运行 **UmaPS.exe**。
2. 在**服务器与游戏**界面选择区服（**Global** 或 **JP**），点击**安装并启动**。
   - 首次运行会自动准备服务端、从游戏提取赛道数据并配置 `hachimi_redirect.dll`。
3. 打开**管理面板**即可管理账号、卡池、活动和服务器参数。
4. 通过 Steam 或应用内的启动按钮进入游戏。

> **默认端口**：Global 为 HTTPS `8443`（面板 `http://localhost:8189`），JP 为 HTTPS `8444`（面板 `http://localhost:8190`）。

---

## 编译桌面端应用（`umaps-app`）

在 `umaps-app` 目录下执行：

```bash
npm ci
npm run tauri:build
```

编译后的可执行文件位于 `umaps-app/src-tauri/target/release/umaps-app.exe`。
