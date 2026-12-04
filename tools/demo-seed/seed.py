"""Fill Telegram's TEST servers with demo chats for recording a concept.

Creates the accounts from content.py (phones 99966 2 BB NN, login code 22222), their profiles, contacts, groups,
a channel, messages, reactions, polls, folders and stories. Nothing here touches production Telegram.

Environment:
  TG_API_ID, TG_API_HASH  your own app credentials from https://my.telegram.org/apps
  SEED_BASE               two digits (10-99) that pick the phone block; empty = random
  STORIES_ONLY            "true" to only post fresh stories (they expire after 24 hours); needs SEED_BASE
"""
import asyncio
import io
import os
import random
import sys

from telethon import TelegramClient, errors
from telethon.sessions import StringSession
from telethon.tl import functions, types

import art
import content

TEST_DC = (2, "149.154.167.40", 80)
LOGIN_CODE = "22222"
PAUSE = 0.5


def phone_for(base, offset):
    return f"999662{base:02d}{offset:02d}"


def twe(text):
    return types.TextWithEntities(text=text, entities=[])


async def call(factory, what="request", tries=5):
    """Run a request, waiting out flood limits. Returns None if it keeps failing."""
    for attempt in range(tries):
        try:
            return await factory()
        except errors.FloodWaitError as e:
            wait = e.seconds + 1
            if wait > 600:
                print(f"  ! {what}: flood wait {wait}s is too long, skipping")
                return None
            print(f"  … {what}: flood wait {wait}s")
            await asyncio.sleep(wait)
        except (errors.RPCError, ValueError) as e:
            print(f"  ! {what}: {type(e).__name__}: {e}")
            if attempt >= 1:
                return None
            await asyncio.sleep(2)
    return None


class Seeder:
    def __init__(self, api_id, api_hash, base):
        self.api_id, self.api_hash, self.base = api_id, api_hash, base
        self.clients = {}
        self.users = {}            # users[a][b] -> InputUser of b as seen by a
        self.channels = {}         # key -> (channel id, owner's access hash)
        self.entities = {}         # (account, key) -> InputChannel as seen by that account
        self.ids = {}              # (scene key, label) -> message id, or {account: id} in private chats

    # Accounts ---------------------------------------------------------------------------------------------------------

    async def login_all(self):
        for key, (offset, first, last, _bio, _ava, _nick) in content.ACCOUNTS.items():
            phone = phone_for(self.base, offset)
            client = TelegramClient(StringSession(), self.api_id, self.api_hash)
            client.session.set_dc(*TEST_DC)
            for attempt in range(3):
                try:
                    await client.start(phone=phone, code_callback=lambda: LOGIN_CODE, first_name=first, last_name=last)
                    break
                except errors.FloodWaitError as e:
                    print(f"  … login {key}: flood wait {e.seconds}s")
                    await asyncio.sleep(e.seconds + 1)
            me = await client.get_me()
            print(f"✓ {key}: +{phone} (id {me.id})")
            self.clients[key] = client

    async def setup_profiles(self):
        for key, (_offset, first, last, bio, ava, _nick) in content.ACCOUNTS.items():
            c = self.clients[key]
            await call(lambda: c(functions.account.UpdateProfileRequest(first_name=first, last_name=last, about=bio)), f"profile {key}")
            me = await c.get_me()
            if not me.photo:
                pic = art.avatar(*ava)
                upload = await c.upload_file(art.jpeg_bytes(pic, "avatar.jpg"))
                await call(lambda: c(functions.photos.UploadProfilePhotoRequest(file=upload)), f"avatar {key}")
            await asyncio.sleep(PAUSE)

    async def import_contacts(self):
        for a, c in self.clients.items():
            contacts = []
            for i, (b, (offset, first, last, *_rest)) in enumerate(content.ACCOUNTS.items()):
                if a == b:
                    continue
                nick = content.ACCOUNTS[b][5]
                if a == content.ME and nick:
                    first, last = nick, ""
                contacts.append(types.InputPhoneContact(client_id=i, phone=phone_for(self.base, offset), first_name=first, last_name=last))
            result = await call(lambda: c(functions.contacts.ImportContactsRequest(contacts=contacts)), f"contacts {a}")
            by_phone = {u.phone: u for u in (result.users if result else [])}
            self.users[a] = {}
            for b, (offset, *_rest) in content.ACCOUNTS.items():
                user = by_phone.get(phone_for(self.base, offset))
                if user is not None:
                    self.users[a][b] = types.InputUser(user.id, user.access_hash)
            print(f"✓ contacts of {a}: {len(self.users[a])}")
            await asyncio.sleep(PAUSE)

    # Peers ------------------------------------------------------------------------------------------------------------

    async def channel_for(self, account, key):
        if (account, key) not in self.entities:
            cid, _ = self.channels[key]
            c = self.clients[account]
            await c.get_dialogs(limit=100)
            entity = await c.get_input_entity(types.PeerChannel(cid))
            self.entities[(account, key)] = types.InputChannel(entity.channel_id, entity.access_hash)
        return self.entities[(account, key)]

    async def peer_for(self, account, scene):
        if scene["type"] == "saved":
            return "me"
        if scene["type"] == "private":
            other = scene["with"] if account == content.ME else content.ME
            return self.users[account][other]
        return await self.channel_for(account, scene["key"])

    # Scenes -----------------------------------------------------------------------------------------------------------

    async def create_chat(self, scene):
        owner_key = scene["owner"]
        owner = self.clients[owner_key]
        is_group = scene["type"] == "group"
        result = await call(lambda: owner(functions.channels.CreateChannelRequest(
            title=scene["title"], about=scene.get("about", ""), megagroup=is_group, broadcast=not is_group)), f"create {scene['key']}")
        channel = result.chats[0]
        self.channels[scene["key"]] = (channel.id, channel.access_hash)
        self.entities[(owner_key, scene["key"])] = types.InputChannel(channel.id, channel.access_hash)
        inp = self.entities[(owner_key, scene["key"])]
        invite = [self.users[owner_key][m] for m in scene["members"] if m in self.users[owner_key]]
        await call(lambda: owner(functions.channels.InviteToChannelRequest(channel=inp, users=invite)), f"invite {scene['key']}")
        if scene.get("photo"):
            upload = await owner.upload_file(art.jpeg_bytes(art.render(scene["photo"]), "chat.jpg"))
            await call(lambda: owner(functions.channels.EditPhotoRequest(channel=inp, photo=types.InputChatUploadedPhoto(file=upload))), f"photo {scene['key']}")
        print(f"✓ created {scene['title']}")

    def scene_key(self, scene):
        return scene.get("key") or f"{scene['type']}:{scene.get('with', '')}"

    def id_for(self, scene, label, account):
        value = self.ids.get((self.scene_key(scene), label))
        return value.get(account) if isinstance(value, dict) else value

    async def send(self, scene, m):
        acc = m["from"]
        c = self.clients[acc]
        peer = await self.peer_for(acc, scene)
        reply = self.id_for(scene, m["reply_to"], acc) if m.get("reply_to") else None
        text = m.get("text", "")

        if m.get("photo"):
            make = lambda: c.send_file(peer, art.jpeg_bytes(art.render(m["photo"]), m["photo"] + ".jpg"), caption=text, reply_to=reply)
        elif m.get("doc"):
            def make():
                f = io.BytesIO(art.tiny_pdf("Onboarding v7 - final (really final)"))
                f.name = m["doc"]
                return c.send_file(peer, f, force_document=True, caption=text, reply_to=reply)
        elif m.get("geo"):
            lat, lon = m["geo"]
            make = lambda: c.send_file(peer, types.InputMediaGeoPoint(geo_point=types.InputGeoPoint(lat=lat, long=lon)))
        elif m.get("poll"):
            p = m["poll"]
            media = types.InputMediaPoll(poll=types.Poll(
                id=random.getrandbits(62), question=twe(p["question"]), hash=0,
                answers=[types.PollAnswer(text=twe(t), option=bytes([i])) for i, t in enumerate(p["options"])]))
            make = lambda: c.send_file(peer, media)
        elif m.get("forward"):
            src_key, label = m["forward"]
            src_id = self.ids.get((src_key, label))
            src_peer = await self.channel_for(acc, src_key)
            make = lambda: c.forward_messages(peer, src_id, from_peer=src_peer)
        else:
            make = lambda: c.send_message(peer, text, reply_to=reply)

        msg = await call(make, f"{self.scene_key(scene)} message")
        if isinstance(msg, list):
            msg = msg[0] if msg else None
        if msg is None:
            return None

        # Message ids are shared in groups and channels, but each side of a private chat has its own.
        if scene["type"] == "private":
            other = scene["with"] if acc == content.ME else content.ME
            got = await self.clients[other].get_messages(await self.peer_for(other, scene), limit=1)
            ids = {acc: msg.id, other: got[0].id if got else None}
        else:
            ids = msg.id
        if m.get("label"):
            self.ids[(self.scene_key(scene), m["label"])] = ids

        def own_id(account):
            return ids.get(account) if isinstance(ids, dict) else ids

        if m.get("pin"):
            await call(lambda: c(functions.messages.UpdatePinnedMessageRequest(peer=peer, id=msg.id, silent=True)), "pin")
        for voter, option in (m.get("poll") or {}).get("votes", {}).items():
            vpeer = await self.peer_for(voter, scene)
            await call(lambda: self.clients[voter](functions.messages.SendVoteRequest(peer=vpeer, msg_id=own_id(voter), options=[bytes([option])])), f"vote {voter}")
        for reactor, emoji in m.get("react", {}).items():
            rpeer = await self.peer_for(reactor, scene)
            await call(lambda: self.clients[reactor](functions.messages.SendReactionRequest(
                peer=rpeer, msg_id=own_id(reactor), reaction=[types.ReactionEmoji(emoticon=emoji)])), f"react {reactor} {emoji}")
        return msg

    async def play(self, scene):
        if scene["type"] in ("group", "channel"):
            await self.create_chat(scene)
        me = self.clients[content.ME]
        me_peer = await self.peer_for(content.ME, scene)
        reading = True
        for m in scene["messages"]:
            if m.get("unread") and reading:
                # `me` has read everything up to here; what follows stays unread.
                await call(lambda: me.send_read_acknowledge(me_peer), "read")
                reading = False
            await self.send(scene, m)
            await asyncio.sleep(PAUSE)
        if reading and scene["type"] != "saved":
            await call(lambda: me.send_read_acknowledge(me_peer), "read")
        print(f"✓ {scene.get('title') or self.scene_key(scene)}: {len(scene['messages'])} messages")

    # Folders and stories ----------------------------------------------------------------------------------------------

    async def folders(self):
        me = self.clients[content.ME]
        emoticons = {2: "💼", 3: "🏠"}
        for fid, title, refs in content.FOLDERS:
            peers = []
            for ref in refs:
                if ref.startswith("@"):
                    ch = await self.channel_for(content.ME, ref[1:])
                    peers.append(types.InputPeerChannel(ch.channel_id, ch.access_hash))
                else:
                    u = self.users[content.ME][ref]
                    peers.append(types.InputPeerUser(u.user_id, u.access_hash))
            folder = types.DialogFilter(id=fid, title=twe(title), pinned_peers=[], include_peers=peers, exclude_peers=[],
                                        emoticon=emoticons.get(fid))
            await call(lambda: me(functions.messages.UpdateDialogFilterRequest(id=fid, filter=folder)), f"folder {title}")
        print("✓ folders")

    async def stories(self):
        for acc, picture, text in content.STORIES:
            c = self.clients[acc]
            upload = await c.upload_file(art.jpeg_bytes(art.render(picture), "story.jpg"))
            await call(lambda: c(functions.stories.SendStoryRequest(
                peer=types.InputPeerSelf(), media=types.InputMediaUploadedPhoto(file=upload),
                privacy_rules=[types.InputPrivacyValueAllowAll()], caption=text,
                random_id=random.getrandbits(62), period=86400)), f"story {acc}")
            await asyncio.sleep(PAUSE)
        print(f"✓ stories: {len(content.STORIES)}")


async def main():
    api_id, api_hash = os.environ.get("TG_API_ID"), os.environ.get("TG_API_HASH")
    if not api_id or not api_hash:
        sys.exit("Set TG_API_ID and TG_API_HASH (your own, from https://my.telegram.org/apps).")
    raw_base = (os.environ.get("SEED_BASE") or "").strip()
    stories_only = (os.environ.get("STORIES_ONLY") or "").lower() == "true"
    if stories_only and not raw_base:
        sys.exit("STORIES_ONLY needs SEED_BASE: the two digits printed by the full run.")
    base = int(raw_base) if raw_base else random.randint(10, 99)
    if not 10 <= base <= 99:
        sys.exit("SEED_BASE must be two digits, 10-99.")

    seeder = Seeder(int(api_id), api_hash, base)
    print(f"Phone block {base}: accounts +99966 2{base:02d}01 … 2{base:02d}{len(content.ACCOUNTS):02d}")
    await seeder.login_all()
    if not stories_only:
        await seeder.setup_profiles()
        await seeder.import_contacts()
        for scene in content.SCENES:
            await seeder.play(scene)
        await seeder.folders()
    await seeder.stories()

    main_phone = phone_for(base, content.ACCOUNTS[content.ME][0])
    summary = (
        "## Демо-данные готовы\n\n"
        f"- Номер для входа: **+999 66 2 {main_phone[6:8]} {main_phone[8:]}** (`{main_phone}`)\n"
        f"- Код: **{LOGIN_CODE}**\n"
        f"- Блок номеров (для обновления сторис): **{base}**\n"
        "- Сервер: тестовый (запуск приложения с `--ui-test`)\n"
    )
    print(summary)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write(summary)
    for c in seeder.clients.values():
        await c.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
