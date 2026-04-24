"""Instagram client setup with session persistence."""
from __future__ import annotations

import logging
import os
from pathlib import Path

from instagrapi import Client
from instagrapi.exceptions import BadPassword, ChallengeRequired, LoginRequired

logger = logging.getLogger(__name__)


def build_client(
    username: str | None,
    password: str | None,
    sessionid: str | None = None,
    session_file: Path = Path(".session.json"),
) -> Client:
    """
    Build and return an authenticated instagrapi Client.

    Tries auth in this order:
    1) Cached .session.json
    2) IG_SESSIONID from environment (.env)
    3) Username/password login

    Falls back between methods when possible.
    Saves session after successful login.

    Raises:
        SystemExit: if credentials are invalid or challenge required.
    """
    cl = Client()
    cl.delay_range = [1, 3]  # base delay, overridden per-request in hashtag.py

    # 1) Cached settings first
    if session_file.exists():
        try:
            cl.load_settings(session_file)
            # Re-auth can succeed with either sessionid or user/pass
            if username and password:
                cl.login(username, password)
            else:
                cl.get_timeline_feed()
            logger.info("Session loaded from %s", session_file)
            return cl
        except Exception as e:
            logger.warning("Cached session invalid (%s), re-logging in...", e)

    # 2) sessionid fallback
    # Prefer explicit value passed from AppConfig (.env), then OS env fallback
    sessionid = (sessionid or os.getenv("IG_SESSIONID", "")).strip()
    if sessionid:
        try:
            cl.login_by_sessionid(sessionid)
            cl.dump_settings(session_file)
            logger.info("Logged in via IG_SESSIONID and saved session to %s", session_file)
            return cl
        except Exception as e:
            logger.warning("IG_SESSIONID login failed (%s), trying username/password...", e)

    # 3) Fresh username/password login
    if not username or not password:
        logger.error(
            "No valid auth method found. Provide either:\n"
            "- IG_SESSIONID in .env, or\n"
            "- IG_USERNAME + IG_PASSWORD in .env"
        )
        raise SystemExit(1)

    try:
        cl.login(username, password)
        cl.dump_settings(session_file)
        logger.info("Logged in and session saved to %s", session_file)
        return cl
    except BadPassword as e:
        logger.error(
            "Login failed (BadPassword): %s\n"
            "If your password is correct, your IP may be temporarily blocked by Instagram.\n"
            "Try: wait a few hours, use a VPN, or log in manually from a browser first.",
            e,
        )
        raise SystemExit(1)
    except ChallengeRequired:
        logger.error("Instagram challenge required. Log in manually first.")
        raise SystemExit(1)
    except LoginRequired:
        logger.error("Login required but failed. Check credentials.")
        raise SystemExit(1)
