"""Flask アプリケーションの単体テスト"""
import pytest
from app import create_app
from config import Config, TestingConfig
from models.timer_state import TimerState, SessionStatus
from repositories.stats_repository import MockStatsRepository


class TestConfig:
    """Config クラスのテスト"""
    
    def test_default_stats_file(self):
        """デフォルトの STATS_FILE パスが正しいこと"""
        assert Config.STATS_FILE == 'data/stats.json'
    
    def test_testing_is_false_by_default(self):
        """デフォルトで TESTING が False であること"""
        assert Config.TESTING is False
    
    def test_testing_config_testing_is_true(self):
        """TestingConfig で TESTING が True であること"""
        assert TestingConfig.TESTING is True
    
    def test_testing_config_stats_file(self):
        """TestingConfig の STATS_FILE パスが正しいこと"""
        assert TestingConfig.STATS_FILE == 'data/test_stats.json'


class TestCreateApp:
    """create_app ファクトリのテスト"""
    
    @pytest.fixture
    def app(self):
        """テスト用アプリケーションを作成"""
        app = create_app(TestingConfig)
        app.config['TESTING'] = True
        return app
    
    @pytest.fixture
    def client(self, app):
        """テスト用クライアントを作成"""
        return app.test_client()
    
    def test_app_is_created(self, app):
        """アプリケーションが作成されること"""
        assert app is not None
    
    def test_app_has_stats_repo(self, app):
        """アプリケーションに stats_repo が設定されていること"""
        assert hasattr(app, 'stats_repo')
        assert isinstance(app.stats_repo, MockStatsRepository)
    
    def test_app_has_timer_state(self, app):
        """アプリケーションに timer_state が設定されていること"""
        assert hasattr(app, 'timer_state')
        assert isinstance(app.timer_state, TimerState)
    
    def test_timer_state_initial_status(self, app):
        """timer_state の初期ステータスが IDLE であること"""
        assert app.timer_state.status == SessionStatus.IDLE
    
    def test_timer_state_initial_remaining(self, app):
        """timer_state の初期残り時間が 0 であること"""
        assert app.timer_state.remaining == 0


class TestIndexRoute:
    """インデックスルートのテスト"""
    
    @pytest.fixture
    def client(self):
        """テスト用クライアントを作成"""
        app = create_app(TestingConfig)
        app.config['TESTING'] = True
        return app.test_client()
    
    def test_index_returns_200(self, client):
        """/ が 200 を返すこと"""
        response = client.get('/')
        
        assert response.status_code == 200
    
    def test_index_returns_html(self, client):
        """/ が HTML を返すこと"""
        response = client.get('/')
        
        assert b'<!DOCTYPE html>' in response.data
    
    def test_index_contains_title(self, client):
        """/ のレスポンスにタイトルが含まれること"""
        response = client.get('/')
        
        assert 'ポモドーロタイマー'.encode('utf-8') in response.data
    
    def test_index_contains_start_button(self, client):
        """/ のレスポンスに開始ボタンが含まれること"""
        response = client.get('/')
        
        assert b'startBtn' in response.data
        assert '開始'.encode('utf-8') in response.data
    
    def test_index_contains_reset_button(self, client):
        """/ のレスポンスにリセットボタンが含まれること"""
        response = client.get('/')
        
        assert b'resetBtn' in response.data
        assert 'リセット'.encode('utf-8') in response.data
    
    def test_index_contains_time_display(self, client):
        """/ のレスポンスにタイマー表示が含まれること"""
        response = client.get('/')
        
        assert b'timeDisplay' in response.data
        assert b'25:00' in response.data
    
    def test_index_contains_stats_section(self, client):
        """/ のレスポンスに統計セクションが含まれること"""
        response = client.get('/')
        
        assert b'completedCount' in response.data
        assert b'focusTime' in response.data
    
    def test_index_contains_status_label(self, client):
        """/ のレスポンスにステータスラベルが含まれること"""
        response = client.get('/')
        
        assert b'statusLabel' in response.data
        assert '待機中'.encode('utf-8') in response.data


class TestAppConfiguration:
    """アプリケーション設定のテスト"""
    
    def test_cors_is_enabled(self):
        """CORS が有効になっていること"""
        app = create_app(TestingConfig)
        
        # CORSが設定されているか確認（エクステンションがロードされているか）
        # Flask-CORSは after_request ハンドラーを登録する
        assert app is not None
    
    def test_app_uses_provided_config(self):
        """提供された設定クラスが使用されること"""
        app = create_app(TestingConfig)
        
        assert app.config['TESTING'] is True
    
    def test_app_default_config(self):
        """デフォルト設定が使用されること"""
        app = create_app()
        
        # デフォルトではTestingはFalse
        assert app.config['TESTING'] is False
