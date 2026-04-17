# ポモドーロタイマー - 段階的実装計画

各段階で**動作確認可能な最小限の機能セット**を実装し、段階的に複雑さを増やしていく構成です。

---

## 📌 Phase 1: プロジェクト基盤構築（所要時間：30分）

**目標：基本的なFlaskアプリが起動でき、簡単なAPIが動作すること**

### 実装項目

- [ ] `requirements.txt`, `requirements-dev.txt` - 依存パッケージ定義
- [ ] `config.py` - アプリケーション設定
- [ ] `models/timer_state.py` - TimerState、SessionStatus の定義
- [ ] `repositories/stats_repository.py` - StatsRepository インターフェースと MockStatsRepository
- [ ] `app.py` - 最小限のFlaskアプリケーション（DI含む）
- [ ] `templates/index.html` - 静的HTMLスケルトン（スタイルなし）

### 動作確認

```bash
python app.py
# http://localhost:5000 でHTMLが表示される
```

### テスト対象

なし（スモークテスト）

---

## 📌 Phase 2: タイマーロジック実装（所要時間：1時間）

**目標：タイマーのビジネスロジックが正常に動作すること**

### 実装項目

- [ ] `services/timer_service.py` - TimerService クラス全機能
  - `start_work_session()`, `start_break_session()`, `tick()`, `reset()`, `get_state()`
- [ ] `models/session_stats.py` - SessionStats データクラス
- [ ] `services/stats_service.py` - StatsService クラス

### 動作確認

```bash
pytest tests/test_timer_service.py -v
# ✓ test_start_work_session
# ✓ test_tick_decrements_remaining
# ✓ test_reset
```

### テスト対象

- [ ] `tests/test_timer_service.py` - TimerService の単体テスト（3-4個）
- [ ] `tests/test_stats_service.py` - StatsService の単体テスト（2-3個）

---

## 📌 Phase 3: データ永続化層実装（所要時間：45分）

**目標：セッション情報がJSONに正常に保存・読込できること**

### 実装項目

- [ ] `repositories/stats_repository.py` - JsonStatsRepository 実装
- [ ] `data/` ディレクトリと `stats.json` の自動生成

### 動作確認

```bash
pytest tests/test_stats_repository.py -v
# ✓ test_save_session
# ✓ test_load_sessions
# ✓ stats.json が自動作成される
```

### テスト対象

- [ ] `tests/test_stats_repository.py` - リポジトリ単体テスト（3-4個）

---

## 📌 Phase 4: API層実装（所要時間：1時間）

**目標：REST APIエンドポイントが正常に動作すること**

### 実装項目

- [ ] `api/timer_routes.py` - 全6個のエンドポイント定義
  - `GET /api/timer/state`
  - `POST /api/timer/start`
  - `POST /api/timer/reset`
  - `GET /api/stats`（最初は pause, complete は実装しない）
- [ ] CORS設定の確認

### 動作確認

```bash
# 別ウィンドウでFlaskを起動
python app.py

# 別のターミナルでcURLでテスト
curl http://localhost:5000/api/timer/state
# {"status": "idle", "remaining": 0, ...}
```

### テスト対象

- [ ] `tests/test_timer_routes.py` - API統合テスト（4-5個）

---

## 📌 Phase 5: 基本的なフロントエンド実装（所要時間：1.5時間）

**目標：ボタンクリックでタイマーが開始・停止・リセットできること**

### 実装項目

- [ ] `static/js/api.js` - TimerAPI クラス（全メソッド）
- [ ] `static/js/timer.js` - Timer クラス（基本的な tick機能）
- [ ] `static/js/ui.js` - TimerUI クラス
  - イベントリスナー設定
  - `handleStartClick()`, `handleResetClick()` の基本実装
  - `updateDisplay()` - 時間表示の更新（MM:SS形式）
  - `updateButtonState()` - ボタン状態の更新
- [ ] `templates/index.html` - UIの基本構造追加
  - タイマー時間表示
  - 開始・リセットボタン
  - 統計表示エリア（ダミー）

### 動作確認

```
ブラウザで http://localhost:5000 を開く
1. 「開始」ボタンをクリック
2. 時間がカウントダウンされる（ブラウザコンソールでログ確認）
3. 「リセット」ボタンで 25:00 に戻る
```

---

## 📌 Phase 6: プログレスバー＆通知実装（所要時間：1時間）

**目標：ビジュアルフィードバックがあり、セッション完了時に通知が表示されること**

### 実装項目

- [ ] `static/js/notifications.js` - Notifications クラス
  - `requestPermission()`, `playSound()`, `notifyCompletion()`
- [ ] `templates/index.html` - SVG円形プログレスバー追加
- [ ] `static/js/ui.js` 追加機能
  - `updateProgressRing()` - プログレスバーの動的更新
  - `updateStatusLabel()` - ステータス表示の更新
  - `onTimerComplete()` - 完了時の通知処理

### 動作確認

```
1. 開始ボタンをクリック
2. 円形プログレスバーが回転する
3. カウントダウン終了時に通知＆音声が鳴る
```

---

## 📌 Phase 7: スタイル＆レスポンシブ対応（所要時間：1時間）

**目標：UIが見栄えよく、モバイル対応できること**

### 実装項目

- [ ] `static/css/style.css` - スタイル実装
  - グラデーション背景
  - カードレイアウト
  - ボタンスタイル
  - レスポンシブメディアクエリ（モバイル：600px以下）
- [ ] `templates/index.html` - ヘッダー＆統計セクション整理

### 動作確認

```
1. ブラウザで表示確認（デスクトップ＆モバイルサイズ）
2. 視覚的な違和感がない
```

---

## 📌 Phase 8: 統計機能完成（所要時間：45分）

**目標：セッション完了時に統計が保存・表示されること**

### 実装項目

- [ ] `services/timer_service.py` - `complete_session()` 実装
- [ ] `api/timer_routes.py` - `POST /api/timer/complete` エンドポイント追加
- [ ] `static/js/ui.js` - 統計表示の動的更新

### 動作確認

```
1. セッションを完了させる（テスト時は時間を縮めて）
2. stats.json にデータが保存される
3. 画面に「完了: 1」「集中時間: 25m 0s」と表示される
```

---

## 📌 Phase 9: 高度な機能＆最適化（所要時間：1.5時間）

**目標：アプリケーションが完全に動作し、ユーザー体験が向上すること**

### 実装項目

- [ ] `services/timer_service.py` - `pause()` の完全実装
- [ ] `api/timer_routes.py` - `POST /api/timer/pause` エンドポイント追加
- [ ] `static/js/ui.js` - クライアント側のサーバー同期機能
- [ ] エラーハンドリング＆バリデーション

### 動作確認

```
1. 一時停止・再開機能が正常に動作
2. 複数セッションの統計が正確に記録される
3. ページリロード後も状態が保持される（任意）
```

---

## 📌 Phase 10: テスト完成＆ドキュメント（所要時間：1時間）

**目標：全機能の単体テスト＆統合テストが完備されること**

### 実装項目

- [ ] `pytest.ini` - pytest設定
- [ ] 全テストファイルの完成：`tests/test_*.py`
- [ ] README.md - 実行方法やAPIドキュメント
- [ ] カバレッジ報告書

### 動作確認

```bash
pytest --cov=. --cov-report=html
# カバレッジ 80%以上
```

---

## 🎯 実装優先度マトリックス

| Phase | 優先度 | 依存関係 | 合計時間 |
|-------|--------|---------|---------|
| 1: 基盤 | 🔴 高 | - | 30分 |
| 2: タイマーロジック | 🔴 高 | Phase 1 | 1時間 |
| 3: データ永続化 | 🔴 高 | Phase 2 | 45分 |
| 4: API | 🔴 高 | Phase 3 | 1時間 |
| 5: 基本UI | 🔴 高 | Phase 4 | 1.5時間 |
| 6: ビジュアル | 🟡 中 | Phase 5 | 1時間 |
| 7: スタイル | 🟡 中 | Phase 6 | 1時間 |
| 8: 統計機能 | 🔴 高 | Phase 7 | 45分 |
| 9: 高度な機能 | 🟡 中 | Phase 8 | 1.5時間 |
| 10: テスト | 🟢 低 | Phase 9 | 1時間 |

**合計所要時間：約 10 時間**

---

## 💡 各段階での検証ポイント

| Phase | 検証方法 | 成功条件 |
|-------|---------|---------|
| 1 | ブラウザアクセス | HTMLが表示される |
| 2 | pytest実行 | 全テスト通過 |
| 3 | JSONファイル確認 | stats.jsonが正常に保存・読込される |
| 4 | curl/Postman | APIが正しいJSONを返す |
| 5 | 主要操作確認 | ボタンクリック→タイマー動作 |
| 6 | 完了イベント | 通知＆音声が動作 |
| 7 | レスポンシブ | モバイルサイズで操作可能 |
| 8 | 統計保存 | stats.jsonへの記録と画面表示 |
| 9 | 一時停止動作 | pause/resume機能が正常 |
| 10 | テストカバレッジ | 80%以上 |

---

## 🚀 推奨される開始方法

1. **Phase 1-4 を一気に実装**（バックエンド開発）
   - サーバーサイドロジックを先に完成させる
   - 各フェーズでテストで検証

2. **Phase 5-7 でUI＆ビジュアルを実装**（フロントエンド開発）
   - APIが完成しているので、呼び出し方に集中できる

3. **Phase 8-10 で仕上げ**（統合＆最適化）
   - 統計機能とテスト完備

この粒度で進めることで、各段階で**動作確認が可能**となり、問題発生が早期に発見できます。
