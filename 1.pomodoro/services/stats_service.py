"""統計管理ロジック（Pure Python）"""
from repositories.stats_repository import StatsRepository
from models.session_stats import SessionStats


class StatsService:
    """統計管理サービス"""
    
    def __init__(self, repository: StatsRepository):
        """
        統計サービスを初期化
        
        Args:
            repository: 統計リポジトリ
        """
        self.repository = repository
    
    def calculate_stats(self) -> SessionStats:
        """
        統計情報を計算
        
        Returns:
            計算されたセッション統計
        """
        data = self.repository.load_sessions()
        
        completed_count = len([s for s in data if s.get("type") == "work"])
        total_focus_time = sum(
            s.get("duration", 0) for s in data if s.get("type") == "work"
        )
        total_break_time = sum(
            s.get("duration", 0) for s in data if s.get("type") == "break"
        )
        
        return SessionStats(
            completed_count=completed_count,
            total_focus_time=total_focus_time,
            total_break_time=total_break_time
        )
    
    def get_stats_dict(self) -> dict:
        """
        統計情報をDict形式で返却
        
        Returns:
            統計情報を含む辞書
        """
        stats = self.calculate_stats()
        return {
            "completed_count": stats.completed_count,
            "total_focus_time": stats.total_focus_time,
            "total_break_time": stats.total_break_time,
            "focus_time_formatted": stats.focus_time_formatted,
            "break_time_formatted": stats.break_time_formatted
        }
