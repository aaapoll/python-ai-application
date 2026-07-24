"""Threads (threads.net) へのブラウザ自動操作クライアント。

Threads には投稿用の公式REST APIエンドポイントを使わず、Playwright で
実際のブラウザ操作（ログイン・投稿）を行う。Meta の UI 変更やボット対策
（チェックポイント・2段階認証）の影響を受けやすいため、以下の方針を取る。

- ログインは `threads_login.py` で一度だけヘッド付きブラウザで行い、
  Cookie などのセッション情報を data/threads_state.json に保存する。
- 投稿時（本クライアント）はそのセッションを読み込んで再利用し、
  毎回ログインし直さないようにする。
- セレクタは Meta 側の変更で壊れやすいため、role/text ベースの
  Playwright ロケータを優先し、失敗時はスクリーンショットを残す。
"""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STATE_PATH = DATA_DIR / "threads_state.json"
DEBUG_SCREENSHOT_PATH = DATA_DIR / "threads_last_error.png"

THREADS_URL = "https://www.threads.net/"
THREADS_LOGIN_URL = "https://www.threads.net/login"


class ThreadsAuthError(Exception):
    """セッションが無効・未ログインの場合に送出される。"""


class ThreadsPostError(Exception):
    """投稿操作に失敗した場合に送出される。"""


def has_saved_session() -> bool:
    return STATE_PATH.exists()


class ThreadsClient:
    def __init__(self, headless: bool = True, timeout_ms: int = 15000):
        self.headless = headless
        self.timeout_ms = timeout_ms

    def _launch(self, p):
        browser = p.chromium.launch(headless=self.headless)
        if STATE_PATH.exists():
            context = browser.new_context(storage_state=str(STATE_PATH))
        else:
            context = browser.new_context()
        context.set_default_timeout(self.timeout_ms)
        return browser, context

    def login(self, username: str, password: str) -> None:
        """ユーザー名・パスワードでログインし、セッションを保存する。

        2段階認証やチェックポイントが出た場合は headless=False で呼び出し、
        表示されたブラウザで手動対応してから続行すること。
        """
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            browser, context = self._launch(p)
            try:
                page = context.new_page()
                page.goto(THREADS_LOGIN_URL, wait_until="domcontentloaded")

                username_field = page.get_by_label("ユーザーネーム、電話番号、メールアドレス").or_(
                    page.locator('input[name="username"]')
                ).or_(page.get_by_placeholder("ユーザーネーム"))
                username_field.first.fill(username)

                password_field = page.locator('input[name="password"]').or_(
                    page.get_by_placeholder("パスワード")
                )
                password_field.first.fill(password)

                login_button = page.get_by_role("button", name="ログイン").or_(
                    page.get_by_role("button", name="Log in")
                )
                login_button.first.click()

                page.wait_for_timeout(5000)

                if "login" in page.url:
                    page.screenshot(path=str(DEBUG_SCREENSHOT_PATH))
                    raise ThreadsAuthError(
                        "ログインが完了しませんでした。2段階認証やチェックポイントが"
                        "表示されている可能性があります。threads_login.py を "
                        "headless=False で実行し、手動で完了させてください。"
                        f"（スクリーンショット: {DEBUG_SCREENSHOT_PATH}）"
                    )

                context.storage_state(path=str(STATE_PATH))
            finally:
                browser.close()

    def is_logged_in(self) -> bool:
        if not STATE_PATH.exists():
            return False
        with sync_playwright() as p:
            browser, context = self._launch(p)
            try:
                page = context.new_page()
                page.goto(THREADS_URL, wait_until="domcontentloaded")
                page.wait_for_timeout(2000)
                return "login" not in page.url
            finally:
                browser.close()

    def post(self, text: str, image_path: str | None = None) -> None:
        """テキスト（と任意で画像1枚）を Threads に投稿する。"""
        if not STATE_PATH.exists():
            raise ThreadsAuthError(
                "保存済みのログインセッションがありません。先に threads_login.py "
                "を実行してログインしてください。"
            )
        with sync_playwright() as p:
            browser, context = self._launch(p)
            try:
                page = context.new_page()
                page.goto(THREADS_URL, wait_until="domcontentloaded")

                if "login" in page.url:
                    raise ThreadsAuthError(
                        "セッションが失効しています。threads_login.py を再実行してください。"
                    )

                new_post_button = page.get_by_role("button", name="新規スレッド").or_(
                    page.get_by_role("button", name="New thread")
                ).or_(page.get_by_label("新規スレッドを作成"))
                new_post_button.first.click(timeout=self.timeout_ms)

                textbox = page.get_by_role("textbox").first
                textbox.click()
                textbox.fill(text)

                if image_path:
                    file_input = page.locator('input[type="file"]')
                    file_input.first.set_input_files(image_path)
                    page.wait_for_timeout(2000)

                post_button = page.get_by_role("button", name="投稿").or_(
                    page.get_by_role("button", name="Post")
                )
                post_button.first.click(timeout=self.timeout_ms)

                page.wait_for_timeout(3000)
                context.storage_state(path=str(STATE_PATH))
            except PlaywrightTimeoutError as e:
                page.screenshot(path=str(DEBUG_SCREENSHOT_PATH))
                raise ThreadsPostError(
                    "投稿操作でタイムアウトしました。Threads側のUI変更により"
                    "セレクタが一致していない可能性があります。"
                    f"（スクリーンショット: {DEBUG_SCREENSHOT_PATH}）"
                ) from e
            finally:
                browser.close()
