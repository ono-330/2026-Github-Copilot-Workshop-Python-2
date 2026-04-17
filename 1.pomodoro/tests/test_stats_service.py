"""StatsService の単体テスト"""
import pytest
from services.stats_service import StatsService
from models.session_stats import SessionStats
from repositories.stats_repository import MockStatsRepository


class TestStatsServiceInit:
    """StatsService 初期化のテスト"""
    
    def test_init_with_repository(self):
        """リポジトリを渡して初期化できること"""
        repo = MockStatsRepository()
        service = StatsService(repo)
        
        assert service.repository is repo


class TestStatsServiceCalculateStats:
    """calculate_stats メソッドのテスト"""
    
    @pytest.fixture
    def service_with_repo(self):
        """テスト用サービスとリポジトリを作成"""
        repo = MockStatsRepository()
        service = StatsService(repo)
        return service, repo
    
    def test_calculate_stats_empty_repository(self, service_with_repo):
        """空のリポジトリで統計が0であること"""
        service, _ = service_with_repo
        
        stats = service.calculate_stats()
        
        assert stats.completed_count == 0
        assert stats.total_focus_time == 0
        assert stats.total_break_time == 0
    
    def test_calculate_stats_returns_session_stats(self, service_with_repo):
        """calculate_stats がSessionStatsを返すこと"""
        service, _ = service_with_repo
        
        stats = service.calculate_stats()
        
        assert isinstance(stats, SessionStats)
    
    def test_calculate_stats_counts_work_sessions(self, service_with_repo):
        """作業セッションが正しくカウントされること"""
        service, repo = service_with_repo
        repo.save_session({"type": "work", "duration": 1500})
        repo.save_session({"type": "work", "duration": 1500})
        repo.save_session({"type": "break", "duration": 300})
        
        stats = service.calculate_stats()
        
        assert stats.completed_count == 2
    
    def test_calculate_stats_sums_focus_time(self, service_with_repo):
        """集中時間が正しく合計されること"""
        service, repo = service_with_repo
        repo.save_session({"type": "work", "duration": 1500})
        repo.save_session({"type": "work", "duration": 1500})
        
        stats = service.calculate_stats()
        
        assert stats.total_focus_time == 3000
    
    def test_calculate_stats_sums_break_time(self, service_with_repo):
        """休憩時間が正しく合計されること"""
        service, repo = service_with_repo
        repo.save_session({"type": "break", "duration": 300})
        repo.save_session({"type": "break", "duration": 900})
        
        stats = service.calculate_stats()
        
        assert stats.total_break_time == 1200
    
    def test_calculate_stats_separates_work_and_break(self, service_with_repo):
        """作業と休憩が正しく分離されること"""
        service, repo = service_with_repo
        repo.save_session({"type": "work", "duration": 1500})
        repo.save_session({"type": "break", "duration": 300})
        repo.save_session({"type": "work", "duration": 1500})
        repo.save_session({"type": "break", "duration": 300})
        
        stats = service.calculate_stats()
        
        assert stats.completed_count == 2
        assert stats.total_focus_time == 3000
        assert stats.total_break_time == 600


class TestStatsServiceGetStatsDict:
    """get_stats_dict メソッドのテスト"""
    
    @pytest.fixture
    def service_with_repo(self):
        """テスト用サービスとリポジトリを作成"""
        repo = MockStatsRepository()
        service = StatsService(repo)
        return service, repo
    
    def test_get_stats_dict_returns_dict(self, service_with_repo):
        """get_stats_dict がdictを返すこと"""
        service, _ = service_with_repo
        
        result = service.get_stats_dict()
        
        assert isinstance(result, dict)
    
    def test_get_stats_dict_contains_completed_count(self, service_with_repo):
        """get_stats_dict にcompleted_countが含まれること"""
        service, _ = service_with_repo
        
        result = service.get_stats_dict()
        
        assert "completed_count" in result
    
    def test_get_stats_dict_contains_total_focus_time(self, service_with_repo):
        """get_stats_dict にtotal_focus_timeが含まれること"""
        service, _ = service_with_repo
        
        result = service.get_stats_dict()
        
        assert "total_focus_time" in result
    
    def test_get_stats_dict_contains_total_break_time(self, service_with_repo):
        """get_stats_dict にtotal_break_timeが含まれること"""
        service, _ = service_with_repo
        
        result = service.get_stats_dict()
        
        assert "total_break_time" in result
    
    def test_get_stats_dict_contains_focus_time_formatted(self, service_with_repo):
        """get_stats_dict にfocus_time_formattedが含まれること"""
        service, _ = service_with_repo
        
        result = service.get_stats_dict()
        
        assert "focus_time_formatted" in result
    
    def test_get_stats_dict_contains_break_time_formatted(self, service_with_repo):
        """get_stats_dict にbreak_time_formattedが含まれること"""
        service, _ = service_with_repo
        
        result = service.get_stats_dict()
        
        assert "break_time_formatted" in result
    
    def test_get_stats_dict_reflects_data(self, service_with_repo):
        """get_stats_dict がデータを正しく反映すること"""
        service, repo = service_with_repo
        repo.save_session({"type": "work", "duration": 1500})
        repo.save_session({"type": "break", "duration": 300})
        
        result = service.get_stats_dict()
        
        assert result["completed_count"] == 1
        assert result["total_focus_time"] == 1500
        assert result["total_break_time"] == 300
        assert result["focus_time_formatted"] == "0h 25m 0s"
        assert result["break_time_formatted"] == "0h 5m 0s"
