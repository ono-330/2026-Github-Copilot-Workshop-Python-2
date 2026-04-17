"""セッション統計データクラス"""
from dataclasses import dataclass


@dataclass
class SessionStats:
    """セッション統計情報"""
    completed_count: int = 0          # 完了セッション数
    total_focus_time: int = 0         # 総集中時間（秒）
    total_break_time: int = 0         # 総休憩時間（秒）
    
    @property
    def focus_time_formatted(self) -> str:
        """
        集中時間を "時間h 分m 秒s" 形式にフォーマット
        
        Returns:
            フォーマットされた時間文字列
        """
        hours = self.total_focus_time // 3600
        minutes = (self.total_focus_time % 3600) // 60
        seconds = self.total_focus_time % 60
        return f"{hours}h {minutes}m {seconds}s"
    
    @property
    def break_time_formatted(self) -> str:
        """
        休憩時間を "時間h 分m 秒s" 形式にフォーマット
        
        Returns:
            フォーマットされた時間文字列
        """
        hours = self.total_break_time // 3600
        minutes = (self.total_break_time % 3600) // 60
        seconds = self.total_break_time % 60
        return f"{hours}h {minutes}m {seconds}s"
