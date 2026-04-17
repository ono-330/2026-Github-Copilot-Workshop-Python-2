"""Flaskメインアプリケーション（DIコンテナ）"""
from flask import Flask, render_template
from flask_cors import CORS

from config import Config
from models.timer_state import TimerState
from repositories.stats_repository import MockStatsRepository


def create_app(config_class=Config):
    """アプリケーションファクトリ"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # CORS対応
    CORS(app)
    
    # DI: リポジトリ初期化（Phase 1ではMockを使用）
    stats_repo = MockStatsRepository()
    
    # DI: タイマー状態初期化
    timer_state = TimerState()
    
    # アプリケーションコンテキストに保存
    app.stats_repo = stats_repo
    app.timer_state = timer_state
    
    # ルート
    @app.route('/')
    def index():
        """メインページ"""
        return render_template('index.html')
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
