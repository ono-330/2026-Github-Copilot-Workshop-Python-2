# ポモドーロタイマー - 実装機能一覧

---

## 🎯 ビジネスロジック層（Pure Python）

### モデル層

- [ ] `models/timer_state.py` - TimerState データクラス（ステータス、残り秒数、進捗率管理）
- [ ] `models/timer_state.py` - SessionStatus Enum（IDLE、WORKING、BREAK_SHORT、BREAK_LONG）
- [ ] `models/session_stats.py` - SessionStats データクラス（完了数、集中時間、休憩時間）

### サービス層

**TimerService：**
- [ ] `services/timer_service.py` - TimerService クラス
  - [ ] `start_work_session()` - 25分作業セッション開始
  - [ ] `start_break_session()` - 5分/15分休憩セッション開始
  - [ ] `tick()` - 1秒ごとのカウントダウン処理
  - [ ] `pause()` - 一時停止機能
  - [ ] `reset()` - リセット機能
  - [ ] `complete_session()` - セッション完了処理と統計保存
  - [ ] `get_state()` - 現在状態をDict形式で返却

**StatsService：**
- [ ] `services/stats_service.py` - StatsService クラス
  - [ ] `calculate_stats()` - 統計情報を計算
  - [ ] `get_stats_dict()` - 統計情報をDict形式で返却

---

## 💾 データアクセス層（リポジトリパターン）

### リポジトリインターフェース

- [ ] `repositories/stats_repository.py` - StatsRepository 抽象クラス
  - [ ] `save_session()` - セッション情報を永続化
  - [ ] `load_sessions()` - セッション情報を読込

### リポジトリ実装

- [ ] `repositories/stats_repository.py` - JsonStatsRepository 実装
  - [ ] JSONファイルの存在確認・自動作成
  - [ ] セッション情報をJSONで保存・読込

### テスト用リポジトリ

- [ ] `repositories/stats_repository.py` - MockStatsRepository（テスト用）
  - [ ] メモリベースのモック実装

---

## 🌐 API層（Flask ルート）

- [ ] `api/timer_routes.py` - Flask ブループリント定義
  - [ ] `GET /api/timer/state` - タイマー状態取得
  - [ ] `POST /api/timer/start` - タイマー開始エンドポイント
  - [ ] `POST /api/timer/pause` - 一時停止エンドポイント
  - [ ] `POST /api/timer/reset` - リセットエンドポイント
  - [ ] `POST /api/timer/complete` - セッション完了エンドポイント
  - [ ] `GET /api/stats` - 統計情報取得エンドポイント

---

## ⚙️ Flask アプリケーション設定

### メインアプリケーション

- [ ] `app.py` - Flaskアプリケーションファクトリ
  - [ ] DI（依存性注入）コンテナの実装
  - [ ] ブループリント登録
  - [ ] CORS設定
  - [ ] `GET /` - HTMLテンプレートレンダリング

### 設定管理

- [ ] `config.py` - アプリケーション設定
  - [ ] Config クラス（本番環境設定）
  - [ ] TestingConfig クラス（テスト用設定）

---

## 🎨 フロントエンド層

### HTMLテンプレート

- [ ] `templates/index.html` - メインHTMLページ
  - [ ] ヘッダー（タイトル）
  - [ ] ステータス表示ラベル
  - [ ] 円形プログレスバー（SVG）
  - [ ] タイマー時間表示（MM:SS）
  - [ ] 開始・一時停止ボタン
  - [ ] リセットボタン
  - [ ] 統計表示セクション（完了数・集中時間）

### JavaScriptモジュール

**Timer クラス：**
- [ ] `static/js/timer.js` - Timer クラス
  - [ ] `start()` - タイマー開始
  - [ ] `tick()` - 1秒ごとのティック処理
  - [ ] `stop()` - タイマー停止
  - [ ] `isActive()` - 実行状態判定

**TimerAPI クラス：**
- [ ] `static/js/api.js` - TimerAPI クラス
  - [ ] `getState()` - タイマー状態取得API呼び出し
  - [ ] `startTimer()` - タイマー開始API呼び出し
  - [ ] `pauseTimer()` - 一時停止API呼び出し
  - [ ] `resetTimer()` - リセットAPI呼び出し
  - [ ] `completeSession()` - セッション完了API呼び出し
  - [ ] `getStats()` - 統計情報取得API呼び出し

**Notifications クラス：**
- [ ] `static/js/notifications.js` - Notifications クラス
  - [ ] `requestPermission()` - ブラウザ通知許可リクエスト
  - [ ] `showNotification()` - ブラウザ通知表示
  - [ ] `playSound()` - 音声アラート再生（Web Audio API）
  - [ ] `notifyCompletion()` - セッション完了時の通知処理

**TimerUI クラス：**
- [ ] `static/js/ui.js` - TimerUI クラス
  - [ ] イベントリスナー設定
  - [ ] `handleStartClick()` - 開始ボタンクリック処理
  - [ ] `handleResetClick()` - リセットボタンクリック処理
  - [ ] `startClientTimer()` - クライアント側タイマー実行
  - [ ] `onTick()` - タイマー更新処理
  - [ ] `onTimerComplete()` - タイマー完了処理
  - [ ] `updateDisplay()` - 画面表示更新
  - [ ] `updateProgressRing()` - プログレスバー更新
  - [ ] `updateStatusLabel()` - ステータステキスト更新
  - [ ] `updateButtonState()` - ボタン状態更新
  - [ ] `initializeUI()` - UI初期化

### スタイルシート

- [ ] `static/css/style.css` - アプリケーションスタイル
  - [ ] グローバルスタイル
  - [ ] グラデーション背景
  - [ ] 円形プログレスバー（SVG）のスタイル
  - [ ] ボタングループとボタンスタイル
  - [ ] 統計セクションのグリッドレイアウト
  - [ ] レスポンシブ対応（モバイル・タブレット・デスクトップ）

---

## 🧪 テスト機能

### TimerService テスト

- [ ] `tests/test_timer_service.py` - TimerService の単体テスト
  - [ ] `test_start_work_session()` - 作業セッション開始テスト
  - [ ] `test_tick_decrements_remaining()` - カウントダウンテスト
  - [ ] `test_complete_session_saves_to_repo()` - セッション完了テスト

### リポジトリテスト

- [ ] `tests/test_stats_repository.py` - リポジトリ層の単体テスト

### API統合テスト

- [ ] `tests/test_timer_routes.py` - Flask API の統合テスト

### テスト設定

- [ ] `pytest.ini` - pytest設定ファイル

---

## 📦 プロジェクト設定ファイル

### 依存パッケージ

- [ ] `requirements.txt` - 本番依存パッケージ
  - Flask
  - flask-cors

- [ ] `requirements-dev.txt` - 開発用依存パッケージ
  - pytest
  - pytest-cov
  - pytest-mock

### データファイル

- [ ] `data/stats.json` - セッション統計データ（自動生成）

---

## 📊 機能分類別サマリー

| カテゴリ | 機能数 | 優先度 |
|--------|------|--------|
| バックエンド（Python） | 15+ | 🔴 高 |
| API エンドポイント | 6 | 🔴 高 |
| フロントエンド（JS） | 25+ | 🔴 高 |
| スタイリング | 複数 | 🟡 中 |
| テスト機能 | 10+ | 🟡 中 |
| 設定ファイル | 5 | 🟢 低 |

---

## 🚀 実装順序（推奨）

1. **プロジェクト設定** - `requirements.txt`, `config.py`
2. **モデル層** - `models/timer_state.py`, `models/session_stats.py`
3. **リポジトリ層** - `repositories/stats_repository.py`
4. **サービス層** - `services/timer_service.py`, `services/stats_service.py`
5. **API層** - `api/timer_routes.py`
6. **Flask アプリケーション** - `app.py`
7. **フロントエンド** - `templates/index.html`, `static/js/*`, `static/css/style.css`
8. **テスト機能** - `tests/*.py`
