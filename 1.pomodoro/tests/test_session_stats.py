"""SessionStats の単体テスト"""
import pytest
from models.session_stats import SessionStats


class TestSessionStatsDefaults:
    """SessionStats デフォルト値のテスト"""
    
    def test_default_completed_count(self):
        """デフォルトの completed_count が0であること"""
        stats = SessionStats()
        
        assert stats.completed_count == 0
    
    def test_default_total_focus_time(self):
        """デフォルトの total_focus_time が0であること"""
        stats = SessionStats()
        
        assert stats.total_focus_time == 0
    
    def test_default_total_break_time(self):
        """デフォルトの total_break_time が0であること"""
        stats = SessionStats()
        
        assert stats.total_break_time == 0


class TestSessionStatsCustomValues:
    """SessionStats カスタム値のテスト"""
    
    def test_custom_initialization(self):
        """カスタム値で初期化できること"""
        stats = SessionStats(
            completed_count=5,
            total_focus_time=7500,
            total_break_time=1500
        )
        
        assert stats.completed_count == 5
        assert stats.total_focus_time == 7500
        assert stats.total_break_time == 1500


class TestSessionStatsFocusTimeFormatted:
    """focus_time_formatted プロパティのテスト"""
    
    def test_zero_time_formatted(self):
        """0秒のフォーマットが正しいこと"""
        stats = SessionStats(total_focus_time=0)
        
        assert stats.focus_time_formatted == "0h 0m 0s"
    
    def test_seconds_only_formatted(self):
        """秒のみのフォーマットが正しいこと"""
        stats = SessionStats(total_focus_time=45)
        
        assert stats.focus_time_formatted == "0h 0m 45s"
    
    def test_minutes_and_seconds_formatted(self):
        """分と秒のフォーマットが正しいこと"""
        stats = SessionStats(total_focus_time=125)  # 2分5秒
        
        assert stats.focus_time_formatted == "0h 2m 5s"
    
    def test_hours_minutes_seconds_formatted(self):
        """時分秒のフォーマットが正しいこと"""
        stats = SessionStats(total_focus_time=3665)  # 1時間1分5秒
        
        assert stats.focus_time_formatted == "1h 1m 5s"
    
    def test_25_minutes_formatted(self):
        """25分（ポモドーロ1セッション）のフォーマットが正しいこと"""
        stats = SessionStats(total_focus_time=1500)
        
        assert stats.focus_time_formatted == "0h 25m 0s"
    
    def test_multiple_hours_formatted(self):
        """複数時間のフォーマットが正しいこと"""
        stats = SessionStats(total_focus_time=10800)  # 3時間
        
        assert stats.focus_time_formatted == "3h 0m 0s"


class TestSessionStatsBreakTimeFormatted:
    """break_time_formatted プロパティのテスト"""
    
    def test_zero_break_time_formatted(self):
        """0秒のフォーマットが正しいこと"""
        stats = SessionStats(total_break_time=0)
        
        assert stats.break_time_formatted == "0h 0m 0s"
    
    def test_5_minutes_break_formatted(self):
        """5分（短休憩）のフォーマットが正しいこと"""
        stats = SessionStats(total_break_time=300)
        
        assert stats.break_time_formatted == "0h 5m 0s"
    
    def test_15_minutes_break_formatted(self):
        """15分（長休憩）のフォーマットが正しいこと"""
        stats = SessionStats(total_break_time=900)
        
        assert stats.break_time_formatted == "0h 15m 0s"
    
    def test_hours_break_formatted(self):
        """1時間以上の休憩のフォーマットが正しいこと"""
        stats = SessionStats(total_break_time=3900)  # 1時間5分
        
        assert stats.break_time_formatted == "1h 5m 0s"
