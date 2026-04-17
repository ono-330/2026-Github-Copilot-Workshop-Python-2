"""データ永続化層（JSON抽象化）"""
from abc import ABC, abstractmethod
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


class MockStatsRepository(StatsRepository):
    """テスト用モックリポジトリ"""
    
    def __init__(self):
        self.sessions: List[Dict] = []
    
    def save_session(self, session: Dict) -> bool:
        """セッションを保存（メモリベース）"""
        self.sessions.append(session)
        return True
    
    def load_sessions(self) -> List[Dict]:
        """すべてのセッションを読込（メモリベース）"""
        return self.sessions.copy()
