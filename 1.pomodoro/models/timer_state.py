"""タイマー状態データクラス"""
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
