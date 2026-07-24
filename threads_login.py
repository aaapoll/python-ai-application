"""Threads への一度限りのログインを行い、セッションを data/threads_state.json に保存するスクリプト。

Streamlit アプリやスケジューラはこのファイルを再利用してログインを省略する。
2段階認証・チェックポイントが出る可能性があるため、必ずヘッド付き（画面が見える状態）
で実行し、必要な確認をブラウザ上で完了させること。

使い方:
    python threads_login.py

環境変数（.env）:
    THREADS_USERNAME
    THREADS_PASSWORD
"""
import os
import sys

from dotenv import load_dotenv

sys.path.append(os.path.dirname(__file__))
from utils.threads_client import ThreadsClient

load_dotenv()


def main():
    username = os.getenv("THREADS_USERNAME")
    password = os.getenv("THREADS_PASSWORD")

    if not username or not password:
        username = username or input("Threads（Instagram）ユーザーネーム: ")
        password = password or input("パスワード: ")

    print("ブラウザを起動してログインします。2段階認証等が表示されたら手動で完了してください。")
    client = ThreadsClient(headless=False)
    client.login(username, password)
    print("ログインに成功し、セッションを data/threads_state.json に保存しました。")


if __name__ == "__main__":
    main()
