# ポモドーロタイマー Webアプリケーション - アーキテクチャ設計書

本ドキュメントは、ポモドーロタイマーアプリケーションの設計・実装方針を定義します。

---

## 📋 概要

| 項目 | 内容 |
|------|------|
| **プロジェクト名** | ポモドーロタイマーWebアプリ |
| **フレームワーク** | Flask（Python） |
| **フロントエンド** | HTML5 / CSS3 / JavaScript（ES6+） |
| **データ永続化** | JSON ファイル |
| **テストフレームワーク** | pytest |

---

## 🏗️ ファイル構成

```
1.pomodoro/
├── app.py                          # Flaskメインアプリケーション（DIコンテナ）
├── config.py                       # 設定管理
├── requirements.txt                # Python依存パッケージ
├── requirements-dev.txt            # 開発用依存パッケージ
├── pytest.ini                      # pytest 設定ファイル
├── models/
│   ├── __init__.py
│   ├── timer_state.py             # タイマー状態データクラス
│   └── session_stats.py           # セッション統計データクラス
├── services/
│   ├── __init__.py
│   ├── timer_service.py           # タイマー管理ロジック（Pure Python）
│   └── stats_service.py           # 統計管理ロジック（Pure Python）
├── repositories/
│   ├── __init__.py
│   └── stats_repository.py        # データ永続化層（JSON抽象化）
├── api/
│   ├── __init__.py
│   └── timer_routes.py            # Flask ルート定義
├── utils/
│   ├── __init__.py
│   └── notifications.py           # 通知（ブラウザ・サウンド）ユーティリティ
├── static/
│   ├── css/
│   │   └── style.css              # スタイル規定
│   └── js/
│       ├── timer.js               # タイマー管理JS（クライアント側カウントダウン）
│       ├── api.js                 # API通信ヘルパー
│       ├── notifications.js       # 通知処理（ブラウザ通知、サウンド再生）
│       └── ui.js                  # UI更新・イベントハンドリング
├── templates/
│   └── index.html                 # メインHTMLテンプレート
├── tests/
│   ├── __init__.py
│   ├── test_timer_service.py      # タイマーサービス単体テスト
│   ├── test_session_stats.py      # 統計サービス単体テスト
│   ├── test_stats_repository.py   # リポジトリ単体テスト
│   └── test_timer_routes.py       # APIルート統合テスト
├── data/
│   └── stats.json                 # セッション統計の永続化ファイル
└── architecture.md                # このファイル
```

---

## 🎯 主要機能一覧

| 機能 | 説明 | 実装層 |
|------|------|--------|
| **25分作業タイマー** | 集中作業の25分間カウントダウン | `TimerService` |
| **5分短休憩** | 作業後の短い休憩（5分）| `TimerService` |
| **タイマー制御** | 開始・停止・リセット操作 | `TimerService` + UI |
| **進捗表示** | 円形プログレスバー表示 | `ui.js` |
| **統計機能** | 完了セッション数・集中時間の記録・表示 | `StatsService` |
| **ブラウザ通知** | タイマー完了時の通知 | `notifications.js` |
| **サウンド通知** | タイマー完了時の音声アラート | `notifications.js` |
| **レスポンシブUI** | モバイル・タブレット・デスクトップ対応 | CSS / HTML |

---

## 🔧 アーキテクチャレイヤー

### 1. ビジネスロジック層（Pure Python）

#### `models/timer_state.py`
タイマーの状態を表現するデータクラス。

```python
from dataclasses import dataclass
from enum import Enum

class SessionStatus(Enum):
    """セッションステータス"""
    IDLE = "idle"                    # 待機中
    WORKING = "working"              # 作業中（25分）
    BREAK_SHORT = "break_short"      # 短休憩中（5分）
    BREAK_LONG = "break_long"        # 長休憩中（15分、オプション）

@dataclass
class TimerState:
    """タイマーの状態を管理"""
    status: SessionStatus = SessionStatus.IDLE
    remaining: int = 0                # 残り秒数
    total_duration: int = 0           # タイマーの合計秒数
    progress: float = 0.0             # 進捗率（0.0 ~ 1.0）
    completed_sessions: int = 0       # 本日の完了セッション数
    
    def calculate_progress(self) -> None:
        """進捗率を計算（テスト可能）"""
        if self.total_duration == 0:
            self.progress = 0.0
        else:
            self.progress = 1.0 - (self.remaining / self.total_duration)
    
    def is_completed(self) -> bool:
        """タイマー完了判定"""
        return self.remaining <= 0
```

#### `models/session_stats.py`
セッション統計を表現するデータクラス。

```python
from dataclasses import dataclass

@dataclass
class SessionStats:
    """セッション統計情報"""
    completed_count: int = 0          # 完了セッション数
    total_focus_time: int = 0         # 総集中時間（秒）
    total_break_time: int = 0         # 総休憩時間（秒）
    
    @property
    def focus_time_formatted(self) -> str:
        """集中時間を "時間分秒" 形式にフォーマット"""
        hours = self.total_focus_time // 3600
        minutes = (self.total_focus_time % 3600) // 60
        seconds = self.total_focus_time % 60
        return f"{hours}h {minutes}m {seconds}s"
```

#### `services/timer_service.py`
タイマーロジック（核となるビジネスロジック）。

**責務：**
- セッション開始・停止・リセット
- カウントダウン管理
- セッション完了判定
- 統計への反映

```python
from models.timer_state import TimerState, SessionStatus
from repositories.stats_repository import StatsRepository
from typing import Optional

class TimerService:
    """タイマー管理サービス"""
    
    WORK_DURATION = 1500          # 25分（秒）
    BREAK_SHORT_DURATION = 300    # 5分（秒）
    BREAK_LONG_DURATION = 900     # 15分（秒）
    
    def __init__(self, state: TimerState, repository: StatsRepository):
        self.state = state
        self.repository = repository
    
    def start_work_session(self) -> bool:
        """作業セッション開始"""
        self.state.status = SessionStatus.WORKING
        self.state.remaining = self.WORK_DURATION
        self.state.total_duration = self.WORK_DURATION
        self.state.calculate_progress()
        return True
    
    def start_break_session(self, is_long: bool = False) -> bool:
        """休憩セッション開始"""
        if is_long:
            self.state.status = SessionStatus.BREAK_LONG
            self.state.remaining = self.BREAK_LONG_DURATION
            self.state.total_duration = self.BREAK_LONG_DURATION
        else:
            self.state.status = SessionStatus.BREAK_SHORT
            self.state.remaining = self.BREAK_SHORT_DURATION
            self.state.total_duration = self.BREAK_SHORT_DURATION
        self.state.calculate_progress()
        return True
    
    def tick(self) -> None:
        """1秒経過させる"""
        if self.state.status != SessionStatus.IDLE and self.state.remaining > 0:
            self.state.remaining -= 1
            self.state.calculate_progress()
    
    def pause(self) -> bool:
        """一時停止"""
        if self.state.status != SessionStatus.IDLE:
            # 一時停止状態はクライアント側で表現（サーバー側はステータス保持）
            return True
        return False
    
    def reset(self) -> bool:
        """リセット"""
        self.state.status = SessionStatus.IDLE
        self.state.remaining = 0
        self.state.total_duration = 0
        self.state.progress = 0.0
        return True
    
    def complete_session(self) -> bool:
        """セッション完了処理"""
        if self.state.status == SessionStatus.IDLE:
            return False
        
        # 統計に保存
        is_work_session = self.state.status == SessionStatus.WORKING
        duration = self.state.total_duration
        
        self.repository.save_session({
            "type": "work" if is_work_session else "break",
            "duration": duration,
            "timestamp": datetime.now().isoformat()
        })
        
        self.state.completed_sessions += 1
        self.reset()
        return True
    
    def get_state(self) -> dict:
        """現在の状態をDict返却"""
        return {
            "status": self.state.status.value,
            "remaining": self.state.remaining,
            "total_duration": self.state.total_duration,
            "progress": self.state.progress,
            "completed_sessions": self.state.completed_sessions
        }
```

#### `services/stats_service.py`
統計計算サービス。

```python
from repositories.stats_repository import StatsRepository
from models.session_stats import SessionStats

class StatsService:
    """統計管理サービス"""
    
    def __init__(self, repository: StatsRepository):
        self.repository = repository
    
    def calculate_stats(self) -> SessionStats:
        """統計情報を計算"""
        data = self.repository.load_sessions()
        
        completed_count = len([s for s in data if s["type"] == "work"])
        total_focus_time = sum(
            s["duration"] for s in data if s["type"] == "work"
        )
        total_break_time = sum(
            s["duration"] for s in data if s["type"] == "break"
        )
        
        return SessionStats(
            completed_count=completed_count,
            total_focus_time=total_focus_time,
            total_break_time=total_break_time
        )
    
    def get_stats_dict(self) -> dict:
        """統計情報をDict返却"""
        stats = self.calculate_stats()
        return {
            "completed_count": stats.completed_count,
            "total_focus_time": stats.total_focus_time,
            "focus_time_formatted": stats.focus_time_formatted
        }
```

---

### 2. データアクセス層（リポジトリパターン）

#### `repositories/stats_repository.py`

**責務：**
- JSON ファイルへのアクセス抽象化
- セッション情報の永続化・読込
- テスト時のモック提供

```python
from abc import ABC, abstractmethod
import json
from pathlib import Path
from typing import List, Dict

class StatsRepository(ABC):
    """統計リポジトリ（インターフェース）"""
    
    @abstractmethod
    def save_session(self, session: Dict) -> bool:
        """セッションを保存"""
        pass
    
    @abstractmethod
    def load_sessions(self) -> List[Dict]:
        """すべてのセッションを読込"""
        pass

class JsonStatsRepository(StatsRepository):
    """JSON ファイルベースのリポジトリ"""
    
    def __init__(self, filepath: str = "data/stats.json"):
        self.filepath = Path(filepath)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self) -> None:
        """JSONファイルの存在確認・作成"""
        if not self.filepath.exists():
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            self.filepath.write_text(json.dumps([]))
    
    def save_session(self, session: Dict) -> bool:
        try:
            sessions = self.load_sessions()
            sessions.append(session)
            self.filepath.write_text(json.dumps(sessions, indent=2))
            return True
        except Exception as e:
            print(f"Error saving session: {e}")
            return False
    
    def load_sessions(self) -> List[Dict]:
        try:
            content = self.filepath.read_text()
            return json.loads(content) if content else []
        except Exception as e:
            print(f"Error loading sessions: {e}")
            return []

class MockStatsRepository(StatsRepository):
    """テスト用モックリポジトリ"""
    
    def __init__(self):
        self.sessions = []
    
    def save_session(self, session: Dict) -> bool:
        self.sessions.append(session)
        return True
    
    def load_sessions(self) -> List[Dict]:
        return self.sessions.copy()
```

---

### 3. API層（Flask ルート）

#### `api/timer_routes.py`

**責務：**
- HTTP エンドポイント定義
- リクエスト・レスポンス処理
- サービス層の呼び出し

```python
from flask import Blueprint, jsonify, request, current_app
from services.timer_service import TimerService
from services.stats_service import StatsService

timer_bp = Blueprint('timer', __name__, url_prefix='/api')

@timer_bp.route('/timer/state', methods=['GET'])
def get_timer_state():
    """現在のタイマー状態取得"""
    service = current_app.timer_service
    return jsonify(service.get_state())

@timer_bp.route('/timer/start', methods=['POST'])
def start_timer():
    """タイマー開始"""
    data = request.get_json()
    is_break = data.get('is_break', False)
    is_long_break = data.get('is_long_break', False)
    
    service = current_app.timer_service
    
    if is_break:
        service.start_break_session(is_long=is_long_break)
    else:
        service.start_work_session()
    
    return jsonify(service.get_state()), 200

@timer_bp.route('/timer/pause', methods=['POST'])
def pause_timer():
    """タイマー一時停止"""
    service = current_app.timer_service
    service.pause()
    return jsonify(service.get_state()), 200

@timer_bp.route('/timer/reset', methods=['POST'])
def reset_timer():
    """タイマーリセット"""
    service = current_app.timer_service
    service.reset()
    return jsonify(service.get_state()), 200

@timer_bp.route('/timer/complete', methods=['POST'])
def complete_session():
    """セッション完了"""
    service = current_app.timer_service
    service.complete_session()
    
    # 統計を更新して返却
    stats_service = current_app.stats_service
    
    return jsonify({
        "timer": service.get_state(),
        "stats": stats_service.get_stats_dict()
    }), 200

@timer_bp.route('/stats', methods=['GET'])
def get_stats():
    """統計情報取得"""
    service = current_app.stats_service
    return jsonify(service.get_stats_dict()), 200
```

---

### 4. Flaskアプリケーション

#### `app.py`

**責務：**
- DI（依存性注入）コンテナ
- Flask アプリケーション初期化
- ブループリント登録

```python
from flask import Flask, render_template
from flask_cors import CORS
import os

from config import Config
from models.timer_state import TimerState
from services.timer_service import TimerService
from services.stats_service import StatsService
from repositories.stats_repository import JsonStatsRepository
from api.timer_routes import timer_bp

def create_app(config_class=Config):
    """アプリケーションファクトリ"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # CORS対応
    CORS(app)
    
    # DI: リポジトリ初期化
    stats_repo = JsonStatsRepository(app.config['STATS_FILE'])
    
    # DI: サービス初期化
    timer_state = TimerState()
    app.timer_service = TimerService(timer_state, stats_repo)
    app.stats_service = StatsService(stats_repo)
    
    # ブループリント登録
    app.register_blueprint(timer_bp)
    
    # ルート
    @app.route('/')
    def index():
        return render_template('index.html')
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
```

#### `config.py`

```python
import os

class Config:
    """アプリケーション設定"""
    STATS_FILE = os.getenv('STATS_FILE', 'data/stats.json')
    DEBUG = os.getenv('DEBUG', True)
    TESTING = False

class TestingConfig(Config):
    """テスト用設定"""
    TESTING = True
```

---

### 5. フロントエンド層

#### `templates/index.html`

**主要要素：**
- 円形プログレスバー表示
- タイマー時間表示（MM:SS）
- 開始・停止・リセットボタン
- 統計表示セクション

```html
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ポモドーロタイマー</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <div class="container">
        <!-- タイトルバー -->
        <header class="header">
            <h1>ポモドーロタイマー</h1>
        </header>
        
        <!-- ステータス表示 -->
        <div class="status-label" id="statusLabel">待機中</div>
        
        <!-- 円形プログレスバー + タイマー表示 -->
        <div class="timer-circle-wrapper">
            <svg class="progress-ring" id="progressRing">
                <circle class="progress-ring__background" />
                <circle class="progress-ring__circle" id="progressCircle" />
            </svg>
            <div class="time-display" id="timeDisplay">25:00</div>
        </div>
        
        <!-- ボタングループ -->
        <div class="button-group">
            <button id="startBtn" class="btn btn-primary">開始</button>
            <button id="resetBtn" class="btn btn-outline">リセット</button>
        </div>
        
        <!-- 統計セクション -->
        <div class="stats-section">
            <div class="stats-grid">
                <div class="stat-card">
                    <label class="stat-label">完了</label>
                    <div class="stat-value" id="completedCount">0</div>
                </div>
                <div class="stat-card">
                    <label class="stat-label">集中時間</label>
                    <div class="stat-value" id="focusTime">0h 0m 0s</div>
                </div>
            </div>
        </div>
    </div>
    
    <script src="{{ url_for('static', filename='js/api.js') }}"></script>
    <script src="{{ url_for('static', filename='js/notifications.js') }}"></script>
    <script src="{{ url_for('static', filename='js/timer.js') }}"></script>
    <script src="{{ url_for('static', filename='js/ui.js') }}"></script>
</body>
</html>
```

#### `static/js/timer.js`

**責務：**
- クライアント側のカウントダウン管理
- 1秒ごとのタイマー更新

```javascript
class Timer {
    constructor() {
        this.intervalId = null;
        this.isRunning = false;
        this.callbacks = {
            onTick: null,
            onComplete: null
        };
    }
    
    start(onTickCallback, onCompleteCallback) {
        if (this.isRunning) return;
        
        this.callbacks.onTick = onTickCallback;
        this.callbacks.onComplete = onCompleteCallback;
        this.isRunning = true;
        
        this.intervalId = setInterval(() => this.tick(), 1000);
    }
    
    tick() {
        if (this.callbacks.onTick) {
            const shouldStop = this.callbacks.onTick();
            if (shouldStop) {
                this.stop();
                if (this.callbacks.onComplete) {
                    this.callbacks.onComplete();
                }
            }
        }
    }
    
    stop() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
            this.isRunning = false;
        }
    }
    
    isActive() {
        return this.isRunning;
    }
}
```

#### `static/js/api.js`

**責務：**
- API通信ヘルパー
- サーバーとの同期

```javascript
class TimerAPI {
    static async getState() {
        return fetch('/api/timer/state')
            .then(res => res.json());
    }
    
    static async startTimer(isBreak = false, isLongBreak = false) {
        return fetch('/api/timer/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ is_break: isBreak, is_long_break: isLongBreak })
        }).then(res => res.json());
    }
    
    static async pauseTimer() {
        return fetch('/api/timer/pause', { method: 'POST' })
            .then(res => res.json());
    }
    
    static async resetTimer() {
        return fetch('/api/timer/reset', { method: 'POST' })
            .then(res => res.json());
    }
    
    static async completeSession() {
        return fetch('/api/timer/complete', { method: 'POST' })
            .then(res => res.json());
    }
    
    static async getStats() {
        return fetch('/api/stats')
            .then(res => res.json());
    }
}
```

#### `static/js/notifications.js`

**責務：**
- ブラウザ通知（Notification API）
- サウンド再生

```javascript
class Notifications {
    static async requestPermission() {
        if ('Notification' in window && Notification.permission === 'default') {
            await Notification.requestPermission();
        }
    }
    
    static showNotification(title, options = {}) {
        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification(title, {
                icon: '/static/img/icon.png',
                ...options
            });
        }
    }
    
    static playSound() {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.value = 800;
        oscillator.type = 'sine';
        
        gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
        
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.5);
    }
    
    static notifyCompletion(sessionType) {
        const message = sessionType === 'work' 
            ? 'セッション完了！休憩しましょう' 
            : '休憩完了！次のセッションを開始しましょう';
        
        this.showNotification('ポモドーロタイマー', { body: message });
        this.playSound();
    }
}
```

#### `static/js/ui.js`

**責務：**
- DOM更新
- イベントハンドリング
- UI状態管理

```javascript
class TimerUI {
    constructor() {
        this.timer = new Timer();
        this.isRunning = false;
        this.currentState = null;
        this.setupEventListeners();
        this.initializeUI();
    }
    
    setupEventListeners() {
        document.getElementById('startBtn').addEventListener('click', 
            () => this.handleStartClick());
        document.getElementById('resetBtn').addEventListener('click', 
            () => this.handleResetClick());
    }
    
    async handleStartClick() {
        if (!this.isRunning) {
            const response = await TimerAPI.startTimer();
            this.currentState = response;
            this.startClientTimer();
        } else {
            this.timer.stop();
            this.isRunning = false;
            this.updateButtonState();
        }
    }
    
    async handleResetClick() {
        this.timer.stop();
        const response = await TimerAPI.resetTimer();
        this.currentState = response;
        this.isRunning = false;
        this.updateDisplay();
        this.updateButtonState();
    }
    
    startClientTimer() {
        this.isRunning = true;
        this.updateButtonState();
        
        this.timer.start(
            () => this.onTick(),
            () => this.onTimerComplete()
        );
    }
    
    onTick() {
        // サーバー状態を定期的に同期
        if (this.currentState.remaining > 0) {
            this.currentState.remaining--;
            this.updateDisplay();
            return false; // 続行
        }
        return true; // 完了
    }
    
    async onTimerComplete() {
        const response = await TimerAPI.completeSession();
        this.currentState = response.timer;
        
        // 統計を更新
        const stats = response.stats;
        document.getElementById('completedCount').textContent = stats.completed_count;
        document.getElementById('focusTime').textContent = stats.focus_time_formatted;
        
        // 通知
        const sessionType = this.currentState.status === 'idle' ? 'work' : 'break';
        Notifications.notifyCompletion(sessionType);
        
        this.isRunning = false;
        this.updateButtonState();
    }
    
    updateDisplay() {
        const mins = Math.floor(this.currentState.remaining / 60);
        const secs = this.currentState.remaining % 60;
        const formatted = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        
        document.getElementById('timeDisplay').textContent = formatted;
        this.updateProgressRing();
        this.updateStatusLabel();
    }
    
    updateProgressRing() {
        const circle = document.getElementById('progressCircle');
        const radius = circle.r.baseVal.value;
        const circumference = radius * 2 * Math.PI;
        const offset = circumference * (1 - this.currentState.progress);
        circle.style.strokeDashoffset = offset;
    }
    
    updateStatusLabel() {
        const statusMap = {
            'working': '作業中',
            'break_short': '休憩中',
            'break_long': '長休憩中',
            'idle': '待機中'
        };
        document.getElementById('statusLabel').textContent = 
            statusMap[this.currentState.status] || '待機中';
    }
    
    updateButtonState() {
        const startBtn = document.getElementById('startBtn');
        const resetBtn = document.getElementById('resetBtn');
        
        startBtn.textContent = this.isRunning ? '一時停止' : '開始';
        startBtn.classList.toggle('active', this.isRunning);
        resetBtn.disabled = !this.isRunning && this.currentState.remaining === 0;
    }
    
    async initializeUI() {
        await Notifications.requestPermission();
        const response = await TimerAPI.getState();
        this.currentState = response;
        
        const stats = await TimerAPI.getStats();
        document.getElementById('completedCount').textContent = stats.completed_count;
        document.getElementById('focusTime').textContent = stats.focus_time_formatted;
        
        this.updateDisplay();
        this.updateButtonState();
    }
}

// アプリケーション初期化
document.addEventListener('DOMContentLoaded', () => {
    new TimerUI();
});
```

#### `static/css/style.css`

**主要要素：**
- 円形プログレスバー
- レスポンシブグリッドレイアウト
- モバイルファースト設計

```css
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 20px;
}

.container {
    background: white;
    border-radius: 20px;
    padding: 40px 30px;
    max-width: 500px;
    width: 100%;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.header {
    text-align: center;
    margin-bottom: 30px;
}

.header h1 {
    font-size: 28px;
    color: #333;
}

.status-label {
    text-align: center;
    font-size: 18px;
    color: #666;
    margin-bottom: 30px;
}

/* 円形プログレスバー */
.timer-circle-wrapper {
    position: relative;
    width: 280px;
    height: 280px;
    margin: 0 auto 40px;
}

.progress-ring {
    width: 100%;
    height: 100%;
    transform: rotate(-90deg);
}

.progress-ring__background {
    fill: none;
    stroke: #e0e0e0;
    stroke-width: 8;
    r: 130;
}

.progress-ring__circle {
    fill: none;
    stroke: #5b6fff;
    stroke-width: 8;
    stroke-linecap: round;
    r: 130;
    stroke-dasharray: 816.78;
    stroke-dashoffset: 0;
    transition: stroke-dashoffset 1s linear;
}

.time-display {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 64px;
    font-weight: bold;
    color: #333;
}

/* ボタングループ */
.button-group {
    display: flex;
    gap: 15px;
    justify-content: center;
    margin-bottom: 40px;
}

.btn {
    padding: 12px 40px;
    border: none;
    border-radius: 25px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    min-width: 120px;
}

.btn-primary {
    background: #5b6fff;
    color: white;
}

.btn-primary:hover {
    background: #4a52cc;
    transform: translateY(-2px);
}

.btn-primary.active {
    background: #ff6b6b;
}

.btn-outline {
    background: white;
    color: #5b6fff;
    border: 2px solid #5b6fff;
}

.btn-outline:hover {
    background: #5b6fff;
    color: white;
}

.btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

/* 統計セクション */
.stats-section {
    background: #f5f5f5;
    border-radius: 15px;
    padding: 20px;
}

.stats-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 15px;
}

.stat-card {
    background: white;
    border-radius: 10px;
    padding: 15px;
    text-align: center;
}

.stat-label {
    display: block;
    font-size: 14px;
    color: #999;
    margin-bottom: 8px;
}

.stat-value {
    font-size: 28px;
    font-weight: bold;
    color: #5b6fff;
}

/* レスポンシブ */
@media (max-width: 600px) {
    .container {
        padding: 30px 20px;
    }
    
    .header h1 {
        font-size: 24px;
    }
    
    .time-display {
        font-size: 48px;
    }
    
    .timer-circle-wrapper {
        width: 220px;
        height: 220px;
    }
    
    .btn {
        padding: 10px 30px;
        font-size: 14px;
    }
}
```

---

## 🧪 テスト戦略

### テストファイル構成

| テストファイル | テスト対象 | テスト方法 |
|--------------|----------|----------|
| `test_timer_service.py` | `TimerService` | 単体テスト（モック使用） |
| `test_stats_repository.py` | リポジトリ層 | 単体テスト |
| `test_timer_routes.py` | Flask API | 統合テスト |

### サンプルテストコード

**tests/test_timer_service.py:**
```python
import pytest
from models.timer_state import TimerState, SessionStatus
from services.timer_service import TimerService
from repositories.stats_repository import MockStatsRepository

class TestTimerService:
    @pytest.fixture
    def setup(self):
        repo = MockStatsRepository()
        state = TimerState()
        service = TimerService(state, repo)
        return service, repo
    
    def test_start_work_session(self, setup):
        service, _ = setup
        result = service.start_work_session()
        
        assert result is True
        assert service.state.status == SessionStatus.WORKING
        assert service.state.remaining == 1500
    
    def test_tick_decrements_remaining(self, setup):
        service, _ = setup
        service.start_work_session()
        service.tick()
        
        assert service.state.remaining == 1499
    
    def test_complete_session_saves_to_repo(self, setup):
        service, repo = setup
        service.start_work_session()
        service.complete_session()
        
        assert len(repo.load_sessions()) == 1
```

---

## 📦 依存パッケージ

**requirements.txt:**
```
Flask==3.0.0
flask-cors==4.0.0
```

**requirements-dev.txt:**
```
pytest==7.4.0
pytest-cov==4.1.0
pytest-mock==3.11.1
```

---

## 🚀 デプロイメント考慮事項

| 項目 | 推奨事項 |
|------|---------|
| **統計ファイル** | 本番環境では SQLite/PostgreSQL への移行を検討 |
| **通知API** | サーバー側で WebSocket 対応も検討 |
| **セッション永続化** | セッションクッキーで複数デバイス対応 |
| **パフォーマンス** | レスポンシブUI は CSS/JS 最小化 |

---

## 📝 さらなる拡張案

- 🎵 複数の通知音から選択可能
- 📊 日/週/月単位の統計表示
- 🎯 カスタムタイマー長設定
- 🌙 ダークモード対応
- 📱 モバイルアプリ化（PWA対応）
- 👥 複数ユーザー対応
- ☁️ クラウドシンク機能
