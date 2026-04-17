"""StatsRepository の単体テスト"""
import pytest
from repositories.stats_repository import StatsRepository, MockStatsRepository


class TestMockStatsRepository:
    """MockStatsRepository のテスト"""
    
    @pytest.fixture
    def repository(self):
        """テスト用リポジトリインスタンスを作成"""
        return MockStatsRepository()
    
    def test_initial_sessions_empty(self, repository):
        """初期状態でセッションリストが空であること"""
        sessions = repository.load_sessions()
        
        assert sessions == []
        assert len(sessions) == 0
    
    def test_save_session_returns_true(self, repository):
        """save_session がTrueを返すこと"""
        session = {"type": "work", "duration": 1500, "timestamp": "2026-04-17T10:00:00"}
        
        result = repository.save_session(session)
        
        assert result is True
    
    def test_save_session_adds_to_list(self, repository):
        """save_session でセッションがリストに追加されること"""
        session = {"type": "work", "duration": 1500, "timestamp": "2026-04-17T10:00:00"}
        
        repository.save_session(session)
        sessions = repository.load_sessions()
        
        assert len(sessions) == 1
        assert sessions[0] == session
    
    def test_save_multiple_sessions(self, repository):
        """複数のセッションを保存できること"""
        session1 = {"type": "work", "duration": 1500, "timestamp": "2026-04-17T10:00:00"}
        session2 = {"type": "break", "duration": 300, "timestamp": "2026-04-17T10:25:00"}
        session3 = {"type": "work", "duration": 1500, "timestamp": "2026-04-17T10:30:00"}
        
        repository.save_session(session1)
        repository.save_session(session2)
        repository.save_session(session3)
        
        sessions = repository.load_sessions()
        
        assert len(sessions) == 3
        assert sessions[0] == session1
        assert sessions[1] == session2
        assert sessions[2] == session3
    
    def test_load_sessions_returns_copy(self, repository):
        """load_sessions が元のリストのコピーを返すこと"""
        session = {"type": "work", "duration": 1500, "timestamp": "2026-04-17T10:00:00"}
        repository.save_session(session)
        
        sessions1 = repository.load_sessions()
        sessions2 = repository.load_sessions()
        
        # 異なるリストオブジェクトであること
        assert sessions1 is not sessions2
        # 内容は同じであること
        assert sessions1 == sessions2
    
    def test_modifying_returned_list_does_not_affect_repository(self, repository):
        """返されたリストを変更しても元のリポジトリに影響しないこと"""
        session = {"type": "work", "duration": 1500, "timestamp": "2026-04-17T10:00:00"}
        repository.save_session(session)
        
        sessions = repository.load_sessions()
        sessions.append({"type": "fake", "duration": 0})
        
        original_sessions = repository.load_sessions()
        
        assert len(original_sessions) == 1
        assert len(sessions) == 2
    
    def test_save_session_with_different_types(self, repository):
        """異なるタイプのセッションを保存できること"""
        work_session = {"type": "work", "duration": 1500}
        short_break = {"type": "break", "duration": 300}
        long_break = {"type": "break", "duration": 900}
        
        repository.save_session(work_session)
        repository.save_session(short_break)
        repository.save_session(long_break)
        
        sessions = repository.load_sessions()
        
        assert sessions[0]["type"] == "work"
        assert sessions[1]["type"] == "break"
        assert sessions[2]["type"] == "break"
        assert sessions[1]["duration"] == 300
        assert sessions[2]["duration"] == 900


class TestStatsRepositoryInterface:
    """StatsRepository インターフェースのテスト"""
    
    def test_mock_repository_is_instance_of_stats_repository(self):
        """MockStatsRepository が StatsRepository のサブクラスであること"""
        repo = MockStatsRepository()
        
        assert isinstance(repo, StatsRepository)
    
    def test_stats_repository_has_save_session_method(self):
        """StatsRepository に save_session メソッドが定義されていること"""
        assert hasattr(StatsRepository, 'save_session')
    
    def test_stats_repository_has_load_sessions_method(self):
        """StatsRepository に load_sessions メソッドが定義されていること"""
        assert hasattr(StatsRepository, 'load_sessions')
