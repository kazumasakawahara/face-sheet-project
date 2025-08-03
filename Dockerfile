# Face-Sheet管理システム Dockerfile
FROM python:3.12-slim

# システムの更新とパッケージインストール
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 作業ディレクトリの設定
WORKDIR /app

# Pythonの依存関係をコピーしてインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションファイルをコピー
COPY . .

# データベースディレクトリを作成
RUN mkdir -p /app/database /app/logs /app/backups /app/pdf_output

# 本番用の設定ファイルを作成
RUN mkdir -p /app/config

# ポート5000を公開
EXPOSE 5000

# 環境変数の設定
ENV FLASK_APP=app.py
ENV FLASK_ENV=production
ENV PYTHONPATH=/app

# アプリケーションの起動
CMD ["python", "app.py"]