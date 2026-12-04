# Demo data for recording concepts

Fills Telegram's **test servers** with made-up people, chats, a channel, photos, polls, reactions, folders and
stories (Almaty, December 2026), so a simulator build started with `--ui-test` has a lived-in account to film.

- Run: GitHub → Actions → **Seed demo data (test servers)** → Run workflow.
- Needs repository secrets `TG_API_ID` and `TG_API_HASH` (your own, from https://my.telegram.org/apps).
- The run summary shows the login: a `+999 66 2 …` number and code `22222`.
- Stories expire after 24 hours: before recording, run again with **stories only** and the same phone block.

Test accounts can be opened by anyone who knows the number, so everything here is fictional.
Edit the people and chats in `content.py`, the pictures in `art.py` (`python3 art.py preview/` renders them all).
