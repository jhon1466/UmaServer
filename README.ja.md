<div align="center">

<img src="umaps-app/public/icon.png" alt="UmaServer" width="140" />

# UmaServer

**『ウマ娘 プリティーダービー』（Global / JP）向けプライベートサーバー ＆ UmaPS デスクトップ管理アプリ**

[![Release](https://img.shields.io/github/v/release/jhon1466/UmaServer?style=plastic&color=ec4899&label=release)](https://github.com/jhon1466/UmaServer/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/jhon1466/UmaServer/total?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/releases)
[![Last commit](https://img.shields.io/github/last-commit/jhon1466/UmaServer?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/commits)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=plastic&logo=python&logoColor=white)
![Tauri](https://img.shields.io/badge/Tauri-2-24C8DB?style=plastic&logo=tauri&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=plastic)
![Steam](https://img.shields.io/badge/Steam-Global%20%7C%20JP-1b2838?style=plastic&logo=steam&logoColor=white)

<a href="https://github.com/jhon1466/UmaServer/releases/latest"><img src="https://img.shields.io/badge/UmaPS%E3%82%92%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89-ec4899?style=plastic&logo=github&logoColor=white" alt="UmaPSをダウンロード" /></a>
<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/Discord%E3%81%AB%E5%8F%82%E5%8A%A0-5865F2?style=plastic&logo=discord&logoColor=white" alt="Discord" /></a>
<a href="https://ko-fi.com/jhon1466"><img src="https://img.shields.io/badge/Ko--fi%20%E3%81%A7%E6%94%AF%E6%8F%B4-FF5E5B?style=plastic&logo=ko-fi&logoColor=white" alt="Ko-fi で支援" /></a>

[Español](README.md) · [English](README.en.md) · [简体中文](README.zh.md) · **日本語**

Global サーバー（`https://127.0.0.1:8443` · 管理パネル `8189`）· JP サーバー（`https://127.0.0.1:8444` · 管理パネル `8190`）

</div>

---

## コミュニティ

<div align="center">

<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/Discord-Discord%E3%81%AB%E5%8F%82%E5%8A%A0-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=404EED" alt="Discord" height="40" /></a>

質問、バグ報告、機能要望などは **Discord サーバー**へどうぞ。最新情報やセットアップのサポートも行っています。

</div>

---

## ゲーム内でできること

UmaServer は **Steam Global 版**および **Steam JP 版**の『ウマ娘 プリティーダービー』をローカルで動かせるプライベートサーバーです。Rust 製レースシミュレーターと UmaPS 管理パネルにより、育成・レース・ガチャ・イベントを自由に楽しめます。

### 育成モード（Career / Single Mode）

- **15 シナリオ対応**（リージョンおよび `master.mdb` に依存）：URAファイナルズ、アオハル杯（Unity Cup）、クライマックス（Trackblazer）、グランドライブ、グランドマスターズ、プロジェクトL'Arc、U.A.F.、大豊食祭、メカウマ娘、The Twinkle Legends、無人島（Design Your Island）、ゆこま温泉（Yukoma Hot Springs）、Beyond Dreams、Festa、Ramen。
- **Rust レースシミュレーション**（`race_exact_rs` / `race_engine_rs`）：Steam インストール先からコース・レーンデータを自動抽出して計算。
- **育成要素を網羅**：ストーリーイベント、隠しイベント、友人カード、スキルヒント、進化スキル（JP）、因子継承、二つ名、殿堂入りウマ娘の保存。

### 競技場・対人レースモード

- **チーム競技場（Team Trials）**：チーム編成、クラス昇降格、勝利報酬ボックス、対戦相手生成、レースアイテム（やる気UPスイーツ、てるてる坊主、内枠/外枠抽選ボール）に完全対応。
- **チャンピオンズミーティング**：リーグ選択・ラウンド1・ラウンド2・決勝までの進行、ステージ時計制御、カスタム対戦相手プール。
- **リーグオブヒーローズ（League of Heroes）**：レースアイテムやスコア集計に対応。
- **デイリーレース、デイリーレジェンドレース、レジェンドレース**。
- **練習レース、ルームマッチ、メインストーリーレース**。

### イベント・キャンペーン

- **ストーリーイベント**、**アグネスタキオンの因子研究**、**トレーナー技能試験**（*Training Challenge*）、**チャレンジマッチ**、**チームビルディング**、**特別移籍**、**おさんぽキャンペーン**、**マップイベント**、**ログインボーナス**、**ミッション**。
- **日付同期・イベントスケジュール**（`date_sync` / `event_schedule`）：過去のイベントや交換所、ホーム画面テーマを好きなタイミングで再現可能。

### ガチャ・ショップ・コレクション

- **ガチャ（Scout）**：`master.mdb` 準拠の排出プール、常設ガチャのプール拡張、天井交換、履歴表示、確率カスタマイズ（`gacha_odds.json`）、開催バナー指定（`banner_lineup`）。
- **育成ウマ娘・サポートカード**：才能開花、覚醒レベル、上限解放、親愛度、ストーリー・名鑑、プレゼントボックス、各種ショップ、ジュエルショップ。
- **カスタムサポートカード ＆ `.umapack` 対応**（`custom_support`）。
- **ライブシアター、ジュークボックス、各種ストーリー、ギャラリー、サークル、フレンド**。

### UmaPS デスクトップアプリ ＆ 管理パネル（`umaps-app.exe`）

- **ワンクリック導入・起動**：Python 仮想環境、TLS 証明書、Rust エンジン、コースデータ抽出、**Hachimi Edge**、`hachimi_redirect.dll` を自動構成。
- **Steam アップデート時の安全同期**：Steam のクライアント更新を検知すると `SaveData.db` を自動バックアップし、公式からの最新 `master.mdb`・アセット取得後に自動で復元＆リダイレクトを再有効化。
- **アカウント管理**：ジュエル、マニー、アイテム、ウマ娘、サポートカード、殿堂入りウマ娘、プロフィール編集、セーブデータのエクスポート/インポート。
- **テスト・サンドボックス設定（`client_config.json`）**：SSR 確率固定、トレーニング失敗率固定、ステータス/絆/ヒント倍率、TP/RP 回復間隔、`servertime` 制御。

---

## 動作要件

- **Windows 10 または 11**
- **Steam 版『ウマ娘 プリティーダービー』**（Global / JP）がインストール済みで、初回データダウンロード（`Persistent/master/master.mdb`）が完了していること
- **Python 3.11 以上**およびインターネット接続（初回セットアップ時）

---

## クイックスタート

1. [Releases](https://github.com/jhon1466/UmaServer/releases/latest) から **umaps-app.exe** をダウンロードして起動します。
2. **サーバーとゲーム**画面でリージョン（**Global** / **JP**）を選択し、**インストールして起動**をクリックします。
   - 初回起動時にサーバーの準備、コースデータの抽出、`hachimi_redirect.dll` の設定が自動で行われます。
3. **管理パネル**を開いてアカウント、ガチャ、イベント、サーバー設定を管理できます。
4. Steam またはアプリ内の起動ボタンからゲームを起動します。

> **デフォルトポート**：Global は HTTPS `8443`（管理パネル `http://localhost:8189`）、JP は HTTPS `8444`（管理パネル `http://localhost:8190`）を使用します。

---

## デスクトップアプリのビルド（`umaps-app.exe`）

`umaps-app` フォルダ内で以下を実行します：

```bash
npm ci
npm run tauri:build
```

実行ファイルは `umaps-app/src-tauri/target/release/umaps-app.exe` に生成されます。
