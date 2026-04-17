"""アプリケーション設定"""
import os


class Config:
    """アプリケーション設定"""
    STATS_FILE = os.getenv('STATS_FILE', 'data/stats.json')
    DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 'yes')
    TESTING = False


class TestingConfig(Config):
    """テスト用設定"""
    TESTING = True
    STATS_FILE = 'data/test_stats.json'
