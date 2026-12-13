<div align="center">

<img src="umaps-app/public/icon.png" alt="UmaServer" width="140" />

# UmaServer

**Private server for *Umamusume: Pretty Derby* (Global & JP) with the UmaPS desktop app and Admin Panel**

[![Release](https://img.shields.io/github/v/release/jhon1466/UmaServer?style=plastic&color=ec4899&label=release)](https://github.com/jhon1466/UmaServer/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/jhon1466/UmaServer/total?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/releases)
[![Last commit](https://img.shields.io/github/last-commit/jhon1466/UmaServer?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/commits)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=plastic&logo=python&logoColor=white)
![Tauri](https://img.shields.io/badge/Tauri-2-24C8DB?style=plastic&logo=tauri&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=plastic)
![Steam](https://img.shields.io/badge/Steam-Global%20%7C%20JP-1b2838?style=plastic&logo=steam&logoColor=white)

<a href="https://github.com/jhon1466/UmaServer/releases/latest"><img src="https://img.shields.io/badge/Download%20UmaPS-ec4899?style=plastic&logo=github&logoColor=white" alt="Download UmaPS" /></a>
<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/Join%20Discord-5865F2?style=plastic&logo=discord&logoColor=white" alt="Discord" /></a>
<a href="https://ko-fi.com/jhon1466"><img src="https://img.shields.io/badge/Support%20me%20on%20Ko--fi-FF5E5B?style=plastic&logo=ko-fi&logoColor=white" alt="Support me on Ko-fi" /></a>

[Español](README.md) · **English** · [简体中文](README.zh.md) · [日本語](README.ja.md)

Global Server (`https://127.0.0.1:8443` · Admin `8189`) · JP Server (`https://127.0.0.1:8444` · Admin `8190`)

</div>

---

## Community

<div align="center">

<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/Discord-Join%20Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=404EED" alt="Discord" height="40" /></a>

Questions, bug reports, or ideas? Join our **Discord server** for release announcements, troubleshooting, and setup help.

</div>

---

## What Can You Do In-Game?

UmaServer runs a local *Umamusume: Pretty Derby* private server for both **Steam Global** and **Steam JP**, powered by Rust race simulators and full control over accounts, banners, and events.

### Career Mode (Training / Single Mode)

- **15 playable scenarios** (depending on region and `master.mdb`): URA Finale, Unity Cup, Make a New Track (Trackblazer), Grand Live, Grand Masters, Project L'Arc, U.A.F. Ready GO!, Great Food Festival, Run! Mecha Umamusume, The Twinkle Legends, Design Your Island, Yukoma Hot Springs, Beyond Dreams, Festa, and Ramen.
- **Rust race simulation** (`race_exact_rs` / `race_engine_rs`) using course and lane geometry extracted directly from your Steam installation.
- **Full career progression**: story events, secret events, Pal cards, skill hints, skill evolution (JP), inspiration/sparks, epithets/honors, and veteran trainee roster saving.

### Competitive & Race Modes

- **Team Trials (`team_stadium`)**: team editing, class promotion, win boxes, opponent pool generation, and full support for race items (*Pleasing Parfait*, *Sunshine/Rainfall Doll*, *Inner/Outer Post Raffle Ball*).
- **Champions Meeting**: full stage progression (League Select, Round 1, Round 2, Finals) with stage clock controls and custom opponent pools.
- **League of Heroes**: full multi-round runs with race items and scoring.
- **Daily Races, Daily Legend Races, and Legend Races**.
- **Practice Races, Room Matches, and Main Story Races**.

### Events & Live Activities

- **Story Events**, **Agnes Tachyon's Factor Research**, **Trainer Aptitude Test** (*Training Challenge*), **Challenge Match**, **Team Building**, **Transfer Requests**, **Campaign Walking**, **Map Events**, **Login Bonuses**, and **Missions**.
- **Date Sync & Event Scheduler** (`date_sync`, `event_schedule`): replay or schedule past events, shops, and home screen themes whenever you want.

### Gacha, Shop & Collection

- **Scouts / Gacha**: real `master.mdb` pools, expanded permanent scout pools, pity exchange, pull history, custom drop rates (`gacha_odds.json`), and custom banner lineups (`banner_lineup`).
- **Trainees & Support Cards**: star unlock, potential/talent upgrades, limit breaks, bond & story archives, Present Box, item shops, and Carat store (instant or receipt mode).
- **Custom Support Cards & Packs** (`custom_support` / `.umapack`).
- **Live Theater (Concerts), Jukebox, Stories, Galleries, Circles, and Friends**.

### UmaPS Desktop App & Admin Panel (`umaps-app.exe`)

- **One-click setup & launch**: automatically sets up the Python venv, TLS certificates, Rust race engines, course asset extraction, **Hachimi Edge**, and `hachimi_redirect.dll`.
- **Safe Steam update sync**: detects when Steam updates the game binary, backs up `SaveData.db`, lets the client fetch the updated official `master.mdb` & assets, and automatically restores your private-server save and redirect.
- **Full account editor**: edit Carats, Monies, items, trainees, support cards, veterans, trainer profile, and export/import saves.
- **Testing & Sandbox knobs (`client_config.json`)**: forced SSR rate (`force_ssr_rate`), training failure rate (`force_failure_rate`), stat/bond/hint multipliers, custom TP/RP recovery, and `servertime` control.

---

## Requirements

- **Windows 10 or 11**.
- **Umamusume: Pretty Derby** installed via **Steam** (Global and/or JP) and launched at least once so `Persistent/master/master.mdb` exists.
- **Python 3.11+** and an internet connection for first-time setup.

---

## Quick Start

1. Download **umaps-app.exe** from [Releases](https://github.com/jhon1466/UmaServer/releases/latest) and open it.
2. In **Server & Game**, select your region (**Global** or **JP**) and click **Install & Start**.
   - The first run sets up the server, extracts race course assets from your Steam install, and configures `hachimi_redirect.dll`.
3. Open **Admin Panel** to manage accounts, banners, events, or server settings.
4. Launch the game from Steam or using the **Play Umamusume** button in the app.

> **Default ports**: Global uses HTTPS `8443` (Admin `http://localhost:8189`); JP uses HTTPS `8444` (Admin `http://localhost:8190`).

---

## Building the Desktop App (`umaps-app.exe`)

Inside `umaps-app`:

```bash
npm ci
npm run tauri:build
```

The executable is built at `umaps-app/src-tauri/target/release/umaps-app.exe`.
