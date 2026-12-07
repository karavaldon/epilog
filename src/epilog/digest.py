"""Fetch new posts for a set of accounts and turn them into a sent digest."""

import logging
import random
import time
from datetime import datetime, timedelta, timezone

import requests

from .config import Config
from .graph import AuthError, Graph, GraphError, NotSupported
from .render import Digest, render, render_parts
from .send import send_email
from .state import State

log = logging.getLogger(__name__)

FIRST_RUN_WINDOW = timedelta(hours=24)
TOKEN_WARNING = timedelta(days=14)


def collect(cfg: Config, accounts: list[str], state: State,
            since: timedelta | None = None) -> tuple[Digest, dict[str, datetime]]:
    """Returns the digest plus the newest post time per account (to save once sent).
    Raises graph.AuthError if the token is rejected."""
    now = datetime.now(timezone.utc)
    graph = Graph(cfg.access_token, cfg.api_version)
    digest = Digest(accounts=[])
    newest: dict[str, datetime] = {}

    for i, username in enumerate(accounts):
        if i:
            time.sleep(1)
        try:
            account = graph.business_discovery(cfg.ig_user_id, username)
        except NotSupported:
            log.info("@%s: not a Business/Creator account", username)
            digest.unsupported.append(username)
            continue
        except AuthError:
            raise
        except (GraphError, requests.RequestException) as e:
            log.warning("@%s: %s", username, e)
            digest.failed.append((username, str(e)))
            continue

        if account.posts:
            newest[username] = max(p.timestamp for p in account.posts)
        cutoff = now - since if since else (state.get(username) or now - FIRST_RUN_WINDOW)
        account.posts = sorted((p for p in account.posts if p.timestamp > cutoff),
                               key=lambda p: p.timestamp, reverse=True)
        log.info("@%s: %d new", username, len(account.posts))
        if account.posts:
            digest.accounts.append(account)

    digest.accounts.sort(key=lambda a: a.posts[0].timestamp, reverse=True)
    if accounts and len(digest.failed) == len(accounts):
        # every single lookup failed — most often the person's own Instagram is no
        # longer a professional account, which is the one thing Epilog can't work without
        digest.notices.append(
            "Instagram wouldn't answer for any of your accounts today. If you switched your "
            "own Instagram back to a personal account, Epilog can't read posts until it's a "
            "Creator or Business account again and linked to your Facebook Page. Otherwise "
            "this is usually temporary and tomorrow's epilog should be back to normal."
        )
    if cfg.token_expires_at and cfg.token_expires_at - now < TOKEN_WARNING:
        days = (cfg.token_expires_at - now).days
        digest.notices.append(
            f"Your Instagram connection expires {cfg.token_expires_at.astimezone():%A, %B %-d}"
            + (" — that's today." if days < 1 else f" — {days} days from now.")
            + " Instagram's connections last about 60 days, so this is routine and nothing has "
            "gone wrong. To renew it, open your Epilog folder and double-click “Reconnect "
            "Instagram”. It takes about two minutes and opens straight to the one step that "
            "needs redoing — your Gmail, your delivery time and your accounts stay as they are. "
            "Epilogs stop arriving until you do."
        )
    return digest, newest


def keep_random_posts(digest: Digest, n: int) -> None:
    posts = [p for a in digest.accounts for p in a.posts]
    picked = {id(p) for p in random.sample(posts, min(n, len(posts)))}
    for a in digest.accounts:
        a.posts = [p for p in a.posts if id(p) in picked]
    digest.accounts = [a for a in digest.accounts if a.posts]


def deliver(cfg: Config, digest: Digest) -> None:
    """Sends the digest, continuing into further emails if one would be too heavy."""
    for part, html, text, images in render_parts(digest):
        send_email(cfg, part.subject, text, html, images)
        size = sum(len(b) for b in images.values()) / 1024 / 1024
        log.info("Sent “%s” to %s (%d posts, %.1f MB of photos)",
                 part.subject, cfg.digest_to, part.post_count, size)


def save_seen(state: State, newest: dict[str, datetime]) -> None:
    for username, ts in newest.items():
        state.mark(username, ts)
    state.save()


def send_reconnected(cfg: Config, username: str, expires_at: datetime | None) -> None:
    """Confirms a renewed Instagram connection. Only sent when reconnecting, not
    during first-time setup, where the welcome email already does this job."""
    from .config import read_accounts
    renew = f"{expires_at.astimezone():%A, %B %-d}" if expires_at else "in about 60 days"
    try:
        send_email(
            cfg, "\u2055 Epilog is reconnected to Instagram",
            f"You're all set \u2014 Epilog is reading Instagram again as @{username}.\n\n"
            f"Your {len(read_accounts())} accounts, your delivery time ({cfg.digest_time}) and your "
            "Gmail are exactly as you left them, so your next epilog arrives in the morning as "
            "usual. To get one right now instead, run `uv run epilog run` in your Epilog folder.\n\n"
            f"This connection lasts until {renew}. Epilog will remind you two weeks before, and "
            "renewing is the same two minutes you just did.\n",
        )
    except Exception as e:  # noqa: BLE001
        log.warning("Reconnected, but couldn't send the confirmation email: %s", e)


def send_auth_alert(cfg: Config, err: Exception) -> None:
    try:
        from .config import read_accounts
        kept = len(read_accounts())
        send_email(
            cfg, "⁕ Reconnect Epilog to Instagram (about two minutes)",
            "Instagram's connections expire about every 60 days, and yours has — so there's no "
            "epilog today. Nothing is broken and nothing is lost.\n\n"
            "To reconnect:\n\n"
            "  1. Open your Epilog folder.\n"
            "  2. Double-click “Reconnect Instagram”.\n"
            "  3. Follow the step it opens to, and paste in a fresh token.\n\n"
            "That's all of it. You won't need your Gmail app password again, and your delivery "
            f"time and your {kept} accounts stay exactly as they are. Epilogs resume the next "
            "morning — or run `uv run epilog run` to get one straight away.\n\n"
            "(Prefer the terminal? `uv run epilog reconnect` opens the same step.)\n\n"
            "—\n"
            f"What Instagram said: {err}\n",
        )
    except Exception as e:  # noqa: BLE001
        log.error("Also couldn't send the alert email: %s", e)
