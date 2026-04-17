"""タイマー管理ロジック（Pure Python）"""
from datetime import datetime
from models.timer_state import TimerState, SessionStatus
from repositories.stats_repository import StatsRepository


class TimerService:
    """タイマー管理サービス"""
    
    WORK_DURATION = 1500          # 25分（秒）
    BREAK_SHORT_DURATION = 300    # 5分（秒）
    BREAK_LONG_DURATION = 900     # 15分（秒）
    
    def __init__(self, state: TimerState, repository: StatsRepository):
        """
        タイマーサービスを初期化
        
        Args:
            state: タイマー状態オブジェクト
            repository: 統計リポジトリ
        """
        self.state = state
        self.repository = repository
    
    def start_work_session(self) -> bool:
        """
        作業セッション開始（25分）
        
        Returns:
            成功した場合はTrue
        """
        self.state.status = SessionStatus.WORKING
        self.state.remaining = self.WORK_DURATION
        self.state.total_duration = self.WORK_DURATION
        self.state.calculate_progress()
        return True
    
    def start_break_session(self, is_long: bool = False) -> bool:
        """
        休憩セッション開始
        
        Args:
            is_long: 長休憩（15分）の場合はTrue、短休憩（5分）の場合はFalse
        
        Returns:
            成功した場合はTrue
        """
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
        """
        一時停止
        
        Returns:
            一時停止できた場合はTrue
        """
        if self.state.status != SessionStatus.IDLE:
            # 一時停止状態はクライアント側で表現（サーバー側はステータス保持）
            return True
        return False
    
    def reset(self) -> bool:
        """
        リセット
        
        Returns:
            常にTrue
        """
        self.state.status = SessionStatus.IDLE
        self.state.remaining = 0
        self.state.total_duration = 0
        self.state.progress = 0.0
        return True
    
    def complete_session(self) -> bool:
        """
        セッション完了処理
        
        Returns:
            完了処理が成功した場合はTrue
        """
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
        
        if is_work_session:
            self.state.completed_sessions += 1
        
        self.reset()
        return True
    
    def get_state(self) -> dict:
        """
        現在の状態をDict形式で返却
        
        Returns:
            タイマー状態を含む辞書
        """
        return {
            "status": self.state.status.value,
            "remaining": self.state.remaining,
            "total_duration": self.state.total_duration,
            "progress": self.state.progress,
            "completed_sessions": self.state.completed_sessions
        }
