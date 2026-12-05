"""Create the mock chats from content.py on Telegram's TEST servers (never production).

Accounts get phones 99966 2 BB NN and log in with code 22222. Prints the main account's phone and writes it to
seed-output.json for the screenshot driver.

Environment: TG_API_ID, TG_API_HASH (your own, from https://my.telegram.org/apps), SEED_BASE (optional, 10-99).
"""
import asyncio
import io
import json
import os
import random
import sys
import urllib.request

from telethon import TelegramClient, errors
from telethon.sessions import StringSession
from telethon.tl import functions, types

import content

TEST_DC = (2, "149.154.167.40", 80)
LOGIN_CODE = "22222"
PAUSE = 0.5


def phone_for(base, offset):
    return f"999662{base:02d}{offset:02d}"


def twe(text):
    return types.TextWithEntities(text=text, entities=[])


_photos = {}


def unsplash(photo_id, width=1280):
    """A photo from Unsplash by id, as a named in-memory file, or None if it can't be fetched."""
    if photo_id not in _photos:
        url = f"https://unsplash.com/photos/{photo_id}/download?force=true&w={width}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (screens seeding)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                _photos[photo_id] = r.read()
            print(f"  photo {photo_id}: {len(_photos[photo_id]) // 1024} KB")
        except Exception as e:  # noqa: BLE001 - a missing photo must not stop the run
            print(f"  ! photo {photo_id}: {e}")
            _photos[photo_id] = None
    data = _photos[photo_id]
    if data is None:
        return None
    f = io.BytesIO(data)
    f.name = f"{photo_id}.jpg"
    return f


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
        except (errors.RPCError, ValueError, TypeError) as e:
            print(f"  ! {what}: {type(e).__name__}: {e}")
            if attempt >= 1:
                return None
            await asyncio.sleep(2)
    return None


class Seeder:
    def __init__(self, api_id, api_hash, base):
        self.api_id, self.api_hash, self.base = api_id, api_hash, base
        self.clients = {}
        self.users = {}        # users[a][b] -> InputUser of b as seen by a
        self.channels = {}     # key -> channel id
        self.entities = {}     # (account, key) -> InputChannel as seen by that account
        self.ids = {}          # (scene key, label) -> message id, or {account: id} in private chats

    async def login_all(self):
        for key, (offset, first, last, _bio, _photo) in content.ACCOUNTS.items():
            phone = phone_for(self.base, offset)
            client = TelegramClient(StringSession(), self.api_id, self.api_hash,
                                    device_model="Screens Seeder", system_version="1.0", app_version="1.0")
            client.session.set_dc(*TEST_DC)
            await self.login(client, key, phone, first, last)
            me = await client.get_me()
            print(f"✓ {key}: +{phone} (id {me.id})")
            self.clients[key] = client

    async def login(self, client, key, phone, first, last):
        """Sign in or sign up with the test code, printing what the server says at each step."""
        await client.connect()
        if await client.is_user_authorized():
            return
        for attempt in range(3):
            try:
                sent = await client.send_code_request(phone)
                print(f"  {key}: code sent as {type(sent.type).__name__}"
                      f"{' (length %s)' % getattr(sent.type, 'length', '') if hasattr(sent.type, 'length') else ''},"
                      f" next {type(sent.next_type).__name__ if sent.next_type else None}")
                code = LOGIN_CODE
                if getattr(sent.type, "length", None) and sent.type.length != len(LOGIN_CODE):
                    code = phone[5] * sent.type.length
                try:
                    result = await client.sign_in(phone, code=code, phone_code_hash=sent.phone_code_hash)
                except errors.PhoneNumberUnoccupiedError:
                    result = None
                if result is None or isinstance(result, types.auth.AuthorizationSignUpRequired):
                    await client.sign_up(code, first, last, phone=phone, phone_code_hash=sent.phone_code_hash)
                return
            except errors.FloodWaitError as e:
                print(f"  … login {key}: flood wait {e.seconds}s")
                await asyncio.sleep(e.seconds + 1)
            except errors.RPCError as e:
                print(f"  ! login {key} attempt {attempt + 1}: {type(e).__name__}: {e}")
                await asyncio.sleep(3)
        raise RuntimeError(f"could not log in {key} (+{phone})")

    async def setup_profiles(self):
        for key, (_offset, first, last, bio, photo) in content.ACCOUNTS.items():
            c = self.clients[key]
            await call(lambda: c(functions.account.UpdateProfileRequest(first_name=first, last_name=last, about=bio)), f"profile {key}")
            me = await c.get_me()
            pic = unsplash(photo, 640)
            if not me.photo and pic is not None:
                upload = await c.upload_file(pic)
                await call(lambda: c(functions.photos.UploadProfilePhotoRequest(file=upload)), f"avatar {key}")
            await asyncio.sleep(PAUSE)

    async def import_contacts(self):
        for a, c in self.clients.items():
            contacts = [types.InputPhoneContact(client_id=i, phone=phone_for(self.base, offset), first_name=first, last_name=last)
                        for i, (b, (offset, first, last, *_)) in enumerate(content.ACCOUNTS.items()) if a != b]
            result = await call(lambda: c(functions.contacts.ImportContactsRequest(contacts=contacts)), f"contacts {a}")
            by_phone = {u.phone: u for u in (result.users if result else [])}
            self.users[a] = {}
            for b, (offset, *_) in content.ACCOUNTS.items():
                user = by_phone.get(phone_for(self.base, offset))
                if user is not None:
                    self.users[a][b] = types.InputUser(user.id, user.access_hash)
            print(f"✓ contacts of {a}: {len(self.users[a])}")
            await asyncio.sleep(PAUSE)

    async def channel_for(self, account, key):
        if (account, key) not in self.entities:
            c = self.clients[account]
            await c.get_dialogs(limit=100)
            entity = await c.get_input_entity(types.PeerChannel(self.channels[key]))
            self.entities[(account, key)] = types.InputChannel(entity.channel_id, entity.access_hash)
        return self.entities[(account, key)]

    async def peer_for(self, account, scene):
        if scene["type"] == "private":
            other = scene["with"] if account == content.ME else content.ME
            return self.users[account][other]
        return await self.channel_for(account, scene["key"])

    def scene_key(self, scene):
        return scene.get("key") or f"private:{scene['with']}"

    async def create_chat(self, scene):
        owner_key = scene["owner"]
        owner = self.clients[owner_key]
        is_group = scene["type"] == "group"
        result = await call(lambda: owner(functions.channels.CreateChannelRequest(
            title=scene["title"], about=scene.get("about", ""), megagroup=is_group, broadcast=not is_group)), f"create {scene['key']}")
        channel = result.chats[0]
        self.channels[scene["key"]] = channel.id
        inp = types.InputChannel(channel.id, channel.access_hash)
        self.entities[(owner_key, scene["key"])] = inp
        invite = [self.users[owner_key][m] for m in scene["members"] if m in self.users[owner_key]]
        await call(lambda: owner(functions.channels.InviteToChannelRequest(channel=inp, users=invite)), f"invite {scene['key']}")
        pic = unsplash(scene["photo"], 640) if scene.get("photo") else None
        if pic is not None:
            upload = await owner.upload_file(pic)
            await call(lambda: owner(functions.channels.EditPhotoRequest(channel=inp, photo=types.InputChatUploadedPhoto(file=upload))), f"photo {scene['key']}")
        print(f"✓ created {scene['title']}")

    async def send(self, scene, m):
        acc = m["from"]
        c = self.clients[acc]
        peer = await self.peer_for(acc, scene)
        key = self.scene_key(scene)
        reply = None
        if m.get("reply_to"):
            ref = self.ids.get((key, m["reply_to"]))
            reply = ref.get(acc) if isinstance(ref, dict) else ref
        text = m.get("text", "")

        if m.get("photo") and unsplash(m["photo"]) is not None:
            make = lambda: c.send_file(peer, unsplash(m["photo"]), caption=text, reply_to=reply)
        elif m.get("geo"):
            lat, lon = m["geo"]
            make = lambda: c.send_file(peer, types.InputMediaGeoPoint(geo_point=types.InputGeoPoint(lat=lat, long=lon)))
        elif m.get("poll"):
            p = m["poll"]
            media = types.InputMediaPoll(poll=types.Poll(
                id=random.getrandbits(62), question=twe(p["question"]), hash=0,
                answers=[types.PollAnswer(text=twe(t), option=bytes([i])) for i, t in enumerate(p["options"])]))
            make = lambda: c.send_file(peer, media)
        else:
            make = lambda: c.send_message(peer, text, reply_to=reply)

        msg = await call(make, f"{key} message")
        if isinstance(msg, list):
            msg = msg[0] if msg else None
        if msg is None:
            return

        # Groups and channels share message ids; each side of a private chat has its own.
        if scene["type"] == "private":
            other = scene["with"] if acc == content.ME else content.ME
            got = await self.clients[other].get_messages(await self.peer_for(other, scene), limit=1)
            ids = {acc: msg.id, other: got[0].id if got else None}
        else:
            ids = msg.id
        if m.get("label"):
            self.ids[(key, m["label"])] = ids

        def own_id(account):
            return ids.get(account) if isinstance(ids, dict) else ids

        for voter, option in (m.get("poll") or {}).get("votes", {}).items():
            vpeer = await self.peer_for(voter, scene)
            await call(lambda: self.clients[voter](functions.messages.SendVoteRequest(
                peer=vpeer, msg_id=own_id(voter), options=[bytes([option])])), f"vote {voter}")
        for reactor, emoji in m.get("react", {}).items():
            rpeer = await self.peer_for(reactor, scene)
            await call(lambda: self.clients[reactor](functions.messages.SendReactionRequest(
                peer=rpeer, msg_id=own_id(reactor), reaction=[types.ReactionEmoji(emoticon=emoji)])), f"react {reactor}")

    async def play(self, scene):
        if scene["type"] in ("group", "channel"):
            await self.create_chat(scene)
        me = self.clients[content.ME]
        me_peer = await self.peer_for(content.ME, scene)
        reading = True
        for m in scene["messages"]:
            if m.get("unread") and reading:
                await call(lambda: me.send_read_acknowledge(me_peer), "read")
                reading = False
            await self.send(scene, m)
            await asyncio.sleep(PAUSE)
        if reading:
            await call(lambda: me.send_read_acknowledge(me_peer), "read")
        print(f"✓ {scene.get('title') or self.scene_key(scene)}: {len(scene['messages'])} messages")


async def main():
    api_id, api_hash = os.environ.get("TG_API_ID"), os.environ.get("TG_API_HASH")
    if not api_id or not api_hash:
        sys.exit("Set TG_API_ID and TG_API_HASH (your own, from https://my.telegram.org/apps).")
    raw = (os.environ.get("SEED_BASE") or "").strip()
    base = int(raw) if raw else random.randint(10, 99)

    seeder = Seeder(int(api_id), api_hash, base)
    print(f"Phone block {base}")
    await seeder.login_all()
    await seeder.setup_profiles()
    await seeder.import_contacts()
    for scene in content.SCENES:
        await seeder.play(scene)

    main_phone = phone_for(base, content.ACCOUNTS[content.ME][0])
    with open("seed-output.json", "w") as f:
        json.dump({"base": base, "phone": main_phone, "code": LOGIN_CODE}, f)
    print(f"Main account: +{main_phone}, code {LOGIN_CODE}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"phone={main_phone}\n")
    for c in seeder.clients.values():
        await c.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
