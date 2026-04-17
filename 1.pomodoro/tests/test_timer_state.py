"""TimerState および SessionStatus の単体テスト"""
import pytest
from models.timer_state import TimerState, SessionStatus


class TestSessionStatus:
    """SessionStatus Enumのテスト"""
    
    def test_idle_status_value(self):
        """IDLE ステータスの値が正しいこと"""
        assert SessionStatus.IDLE.value == "idle"
    
    def test_working_status_value(self):
        """WORKING ステータスの値が正しいこと"""
        assert SessionStatus.WORKING.value == "working"
    
    def test_break_short_status_value(self):
        """BREAK_SHORT ステータスの値が正しいこと"""
        assert SessionStatus.BREAK_SHORT.value == "break_short"
    
    def test_break_long_status_value(self):
        """BREAK_LONG ステータスの値が正しいこと"""
        assert SessionStatus.BREAK_LONG.value == "break_long"


class TestTimerState:
    """TimerState データクラスのテスト"""
    
    def test_default_values(self):
        """デフォルト値が正しく設定されること"""
        state = TimerState()
        
        assert state.status == SessionStatus.IDLE
        assert state.remaining == 0
        assert state.total_duration == 0
        assert state.progress == 0.0
        assert state.completed_sessions == 0
    
    def test_custom_initialization(self):
        """カスタム値で初期化できること"""
        state = TimerState(
            status=SessionStatus.WORKING,
            remaining=1500,
            total_duration=1500,
            progress=0.0,
            completed_sessions=3
        )
        
        assert state.status == SessionStatus.WORKING
        assert state.remaining == 1500
        assert state.total_duration == 1500
        assert state.completed_sessions == 3
    
    def test_calculate_progress_zero_duration(self):
        """total_durationが0の場合、progressは0.0になること"""
        state = TimerState(total_duration=0, remaining=0)
        state.calculate_progress()
        
        assert state.progress == 0.0
    
    def test_calculate_progress_full_remaining(self):
        """残り時間が全体と同じ場合、progressは0.0になること"""
        state = TimerState(total_duration=1500, remaining=1500)
        state.calculate_progress()
        
        assert state.progress == 0.0
    
    def test_calculate_progress_half_remaining(self):
        """残り時間が半分の場合、progressは0.5になること"""
        state = TimerState(total_duration=1500, remaining=750)
        state.calculate_progress()
        
        assert state.progress == 0.5
    
    def test_calculate_progress_no_remaining(self):
        """残り時間が0の場合、progressは1.0になること"""
        state = TimerState(total_duration=1500, remaining=0)
        state.calculate_progress()
        
        assert state.progress == 1.0
    
    def test_calculate_progress_quarter_remaining(self):
        """残り時間が25%の場合、progressは0.75になること"""
        state = TimerState(total_duration=1000, remaining=250)
        state.calculate_progress()
        
        assert state.progress == 0.75
    
    def test_is_completed_true(self):
        """残り時間が0の場合、is_completed()はTrueを返すこと"""
        state = TimerState(remaining=0)
        
        assert state.is_completed() is True
    
    def test_is_completed_false(self):
        """残り時間が0より大きい場合、is_completed()はFalseを返すこと"""
        state = TimerState(remaining=100)
        
        assert state.is_completed() is False
    
    def test_is_completed_negative(self):
        """残り時間が負の場合、is_completed()はTrueを返すこと"""
        state = TimerState(remaining=-1)
        
        assert state.is_completed() is True
