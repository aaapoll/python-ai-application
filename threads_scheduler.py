"""スケジュール登録された Threads 投稿を、時刻が来たら自動投稿するバックグラウンドスクリプト。

Streamlit アプリ（tools/threads_poster.py）でキューに追加した投稿を
data/threads_posts.json から読み込み、予約時刻を過ぎたものを順に投稿する。

事前に threads_login.py で一度ログインしておくこと。

使い方（フォアグラウンドで動かし続ける・cron/systemd等から起動する想定）:
    python threads_scheduler.py
    python threads_scheduler.py --interval 30   # ポーリング間隔（秒）を指定
"""
import argparse
import os
import sys
import time
from datetime import datetime

sys.path.append(os.path.dirname(__file__))
from utils.threads_client import ThreadsClient, ThreadsAuthError, ThreadsPostError, has_saved_session
from utils.threads_queue import due_posts, mark_posted, mark_failed


def run_once(client: ThreadsClient) -> int:
    posts = due_posts(datetime.now())
    for post in posts:
        print(f"[{datetime.now().isoformat()}] 投稿中: {post['id']} - {post['content'][:30]}...")
        try:
            client.post(post["content"], post.get("image_path"))
            mark_posted(post["id"])
            print(f"[{datetime.now().isoformat()}] 投稿完了: {post['id']}")
        except (ThreadsAuthError, ThreadsPostError) as e:
            mark_failed(post["id"], str(e))
            print(f"[{datetime.now().isoformat()}] 投稿失敗: {post['id']} - {e}")
    return len(posts)


def main():
    parser = argparse.ArgumentParser(description="Threads 予約投稿スケジューラ")
    parser.add_argument("--interval", type=int, default=60, help="ポーリング間隔（秒、既定60）")
    parser.add_argument("--once", action="store_true", help="1回だけ実行して終了する")
    args = parser.parse_args()

    if not has_saved_session():
        print("警告: ログインセッションが見つかりません。先に `python threads_login.py` を実行してください。")

    client = ThreadsClient(headless=True)

    if args.once:
        run_once(client)
        return

    print(f"Threads スケジューラを開始しました（{args.interval}秒間隔でポーリング）。Ctrl+Cで停止。")
    try:
        while True:
            run_once(client)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("停止しました。")


if __name__ == "__main__":
    main()
