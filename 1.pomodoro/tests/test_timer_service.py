"""TimerService の単体テスト"""
import pytest
from models.timer_state import TimerState, SessionStatus
from services.timer_service import TimerService
from repositories.stats_repository import MockStatsRepository


class TestTimerServiceConstants:
    """TimerService 定数のテスト"""
    
    def test_work_duration_is_25_minutes(self):
        """作業時間が25分（1500秒）であること"""
        assert TimerService.WORK_DURATION == 1500
    
    def test_break_short_duration_is_5_minutes(self):
        """短休憩時間が5分（300秒）であること"""
        assert TimerService.BREAK_SHORT_DURATION == 300
    
    def test_break_long_duration_is_15_minutes(self):
        """長休憩時間が15分（900秒）であること"""
        assert TimerService.BREAK_LONG_DURATION == 900


class TestTimerServiceStartWorkSession:
    """start_work_session メソッドのテスト"""
    
    @pytest.fixture
    def service(self):
        """テスト用サービスインスタンスを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        return TimerService(state, repo)
    
    def test_start_work_session_returns_true(self, service):
        """start_work_session がTrueを返すこと"""
        result = service.start_work_session()
        
        assert result is True
    
    def test_start_work_session_sets_status_to_working(self, service):
        """start_work_session でステータスがWORKINGになること"""
        service.start_work_session()
        
        assert service.state.status == SessionStatus.WORKING
    
    def test_start_work_session_sets_remaining_to_1500(self, service):
        """start_work_session で残り時間が1500秒になること"""
        service.start_work_session()
        
        assert service.state.remaining == 1500
    
    def test_start_work_session_sets_total_duration_to_1500(self, service):
        """start_work_session で合計時間が1500秒になること"""
        service.start_work_session()
        
        assert service.state.total_duration == 1500
    
    def test_start_work_session_sets_progress_to_zero(self, service):
        """start_work_session で進捗率が0.0になること"""
        service.start_work_session()
        
        assert service.state.progress == 0.0


class TestTimerServiceStartBreakSession:
    """start_break_session メソッドのテスト"""
    
    @pytest.fixture
    def service(self):
        """テスト用サービスインスタンスを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        return TimerService(state, repo)
    
    def test_start_short_break_session_returns_true(self, service):
        """短休憩セッション開始がTrueを返すこと"""
        result = service.start_break_session(is_long=False)
        
        assert result is True
    
    def test_start_short_break_session_sets_status(self, service):
        """短休憩セッションでステータスがBREAK_SHORTになること"""
        service.start_break_session(is_long=False)
        
        assert service.state.status == SessionStatus.BREAK_SHORT
    
    def test_start_short_break_session_sets_remaining_to_300(self, service):
        """短休憩セッションで残り時間が300秒になること"""
        service.start_break_session(is_long=False)
        
        assert service.state.remaining == 300
    
    def test_start_long_break_session_sets_status(self, service):
        """長休憩セッションでステータスがBREAK_LONGになること"""
        service.start_break_session(is_long=True)
        
        assert service.state.status == SessionStatus.BREAK_LONG
    
    def test_start_long_break_session_sets_remaining_to_900(self, service):
        """長休憩セッションで残り時間が900秒になること"""
        service.start_break_session(is_long=True)
        
        assert service.state.remaining == 900


class TestTimerServiceTick:
    """tick メソッドのテスト"""
    
    @pytest.fixture
    def service(self):
        """テスト用サービスインスタンスを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        return TimerService(state, repo)
    
    def test_tick_decrements_remaining(self, service):
        """tick で残り時間が1秒減ること"""
        service.start_work_session()
        initial_remaining = service.state.remaining
        
        service.tick()
        
        assert service.state.remaining == initial_remaining - 1
    
    def test_tick_updates_progress(self, service):
        """tick で進捗率が更新されること"""
        service.start_work_session()
        
        service.tick()
        
        expected_progress = 1 / 1500
        assert abs(service.state.progress - expected_progress) < 0.0001
    
    def test_tick_does_nothing_when_idle(self, service):
        """IDLE状態ではtickで残り時間が変わらないこと"""
        initial_remaining = service.state.remaining
        
        service.tick()
        
        assert service.state.remaining == initial_remaining
    
    def test_tick_does_nothing_when_remaining_is_zero(self, service):
        """残り時間が0のときtickで負にならないこと"""
        service.start_work_session()
        service.state.remaining = 0
        
        service.tick()
        
        assert service.state.remaining == 0
    
    def test_multiple_ticks(self, service):
        """複数回のtickで正しく減少すること"""
        service.start_work_session()
        
        for _ in range(10):
            service.tick()
        
        assert service.state.remaining == 1490


class TestTimerServiceReset:
    """reset メソッドのテスト"""
    
    @pytest.fixture
    def service(self):
        """テスト用サービスインスタンスを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        return TimerService(state, repo)
    
    def test_reset_returns_true(self, service):
        """reset がTrueを返すこと"""
        service.start_work_session()
        
        result = service.reset()
        
        assert result is True
    
    def test_reset_sets_status_to_idle(self, service):
        """reset でステータスがIDLEになること"""
        service.start_work_session()
        
        service.reset()
        
        assert service.state.status == SessionStatus.IDLE
    
    def test_reset_sets_remaining_to_zero(self, service):
        """reset で残り時間が0になること"""
        service.start_work_session()
        
        service.reset()
        
        assert service.state.remaining == 0
    
    def test_reset_sets_total_duration_to_zero(self, service):
        """reset で合計時間が0になること"""
        service.start_work_session()
        
        service.reset()
        
        assert service.state.total_duration == 0
    
    def test_reset_sets_progress_to_zero(self, service):
        """reset で進捗率が0.0になること"""
        service.start_work_session()
        service.tick()
        
        service.reset()
        
        assert service.state.progress == 0.0


class TestTimerServicePause:
    """pause メソッドのテスト"""
    
    @pytest.fixture
    def service(self):
        """テスト用サービスインスタンスを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        return TimerService(state, repo)
    
    def test_pause_returns_true_when_working(self, service):
        """作業中にpauseがTrueを返すこと"""
        service.start_work_session()
        
        result = service.pause()
        
        assert result is True
    
    def test_pause_returns_false_when_idle(self, service):
        """IDLE状態でpauseがFalseを返すこと"""
        result = service.pause()
        
        assert result is False
    
    def test_pause_returns_true_when_on_break(self, service):
        """休憩中にpauseがTrueを返すこと"""
        service.start_break_session()
        
        result = service.pause()
        
        assert result is True


class TestTimerServiceCompleteSession:
    """complete_session メソッドのテスト"""
    
    @pytest.fixture
    def service_with_repo(self):
        """テスト用サービスとリポジトリを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        service = TimerService(state, repo)
        return service, repo
    
    def test_complete_session_returns_false_when_idle(self, service_with_repo):
        """IDLE状態でcomplete_sessionがFalseを返すこと"""
        service, _ = service_with_repo
        
        result = service.complete_session()
        
        assert result is False
    
    def test_complete_session_returns_true_when_working(self, service_with_repo):
        """作業中にcomplete_sessionがTrueを返すこと"""
        service, _ = service_with_repo
        service.start_work_session()
        
        result = service.complete_session()
        
        assert result is True
    
    def test_complete_session_saves_to_repository(self, service_with_repo):
        """complete_session でリポジトリにセッションが保存されること"""
        service, repo = service_with_repo
        service.start_work_session()
        
        service.complete_session()
        
        sessions = repo.load_sessions()
        assert len(sessions) == 1
        assert sessions[0]["type"] == "work"
        assert sessions[0]["duration"] == 1500
    
    def test_complete_session_increments_completed_sessions_for_work(self, service_with_repo):
        """作業セッション完了時にcompleted_sessionsがインクリメントされること"""
        service, _ = service_with_repo
        service.start_work_session()
        
        service.complete_session()
        
        assert service.state.completed_sessions == 1
    
    def test_complete_session_does_not_increment_for_break(self, service_with_repo):
        """休憩セッション完了時にcompleted_sessionsがインクリメントされないこと"""
        service, _ = service_with_repo
        service.start_break_session()
        
        service.complete_session()
        
        assert service.state.completed_sessions == 0
    
    def test_complete_session_resets_state(self, service_with_repo):
        """complete_session 後に状態がリセットされること"""
        service, _ = service_with_repo
        service.start_work_session()
        
        service.complete_session()
        
        assert service.state.status == SessionStatus.IDLE
        assert service.state.remaining == 0


class TestTimerServiceGetState:
    """get_state メソッドのテスト"""
    
    @pytest.fixture
    def service(self):
        """テスト用サービスインスタンスを作成"""
        repo = MockStatsRepository()
        state = TimerState()
        return TimerService(state, repo)
    
    def test_get_state_returns_dict(self, service):
        """get_state がdictを返すこと"""
        result = service.get_state()
        
        assert isinstance(result, dict)
    
    def test_get_state_contains_status(self, service):
        """get_state にstatusが含まれること"""
        result = service.get_state()
        
        assert "status" in result
        assert result["status"] == "idle"
    
    def test_get_state_contains_remaining(self, service):
        """get_state にremainingが含まれること"""
        result = service.get_state()
        
        assert "remaining" in result
    
    def test_get_state_contains_total_duration(self, service):
        """get_state にtotal_durationが含まれること"""
        result = service.get_state()
        
        assert "total_duration" in result
    
    def test_get_state_contains_progress(self, service):
        """get_state にprogressが含まれること"""
        result = service.get_state()
        
        assert "progress" in result
    
    def test_get_state_contains_completed_sessions(self, service):
        """get_state にcompleted_sessionsが含まれること"""
        result = service.get_state()
        
        assert "completed_sessions" in result
    
    def test_get_state_reflects_current_state(self, service):
        """get_state が現在の状態を反映すること"""
        service.start_work_session()
        service.tick()
        
        result = service.get_state()
        
        assert result["status"] == "working"
        assert result["remaining"] == 1499
        assert result["total_duration"] == 1500
