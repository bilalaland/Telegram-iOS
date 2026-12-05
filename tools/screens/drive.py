"""Drive Telegram in the iOS Simulator and take reference screenshots, light and dark.

Usage: python3 drive.py <udid> <phone> <code> <out_dir>
The app must already be installed. It is launched with --ui-test (test servers, wiped data), so it must stay
running for the whole session: relaunching logs out.

Every step is best effort: a failed step is logged and the run goes on. For each step a debug folder keeps the
accessibility tree and a screenshot, so the flow can be adjusted from a run's artifact.
"""
import json
import os
import re
import subprocess
import sys
import time

BUNDLE = os.environ.get("TG_BUNDLE", "ph.telegra.Telegraph")


class Sim:
    def __init__(self, udid, out):
        self.udid, self.out = udid, out
        self.debug = os.path.join(out, "_debug")
        os.makedirs(self.debug, exist_ok=True)
        self.step_no = 0
        self.log = []

    # Low level ---------------------------------------------------------------------------------------------------------

    def run(self, *args, check=False, timeout=60):
        r = subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)
        if check and r.returncode != 0:
            raise RuntimeError(f"{' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
        return r

    def axe(self, *args, check=True):
        """Run an AXe command. If AXe could not confirm a touch was released, it blocks all further input
        ("quarantine") until its record file is deleted; we clear it and carry on. The interrupted input is
        not repeated: the steps check the screen they expect next instead."""
        try:
            r = self.run("axe", *args, "--udid", self.udid, timeout=90)
        except subprocess.TimeoutExpired:
            print(f"  (axe {args[0]} timed out)")
            return subprocess.CompletedProcess(args, 1, "", "timeout")
        text = (r.stderr or "") + (r.stdout or "")
        if "quarantine" in text.lower() or "Input stopped" in text:
            for path in re.findall(r"(/\S+?\.quarantine\.json)", text):
                try:
                    os.remove(path)
                    print(f"  (cleared AXe input block: {os.path.basename(path)})")
                except OSError:
                    pass
            self.clear_quarantine()
            time.sleep(1.5)
            return r
        if check and r.returncode != 0:
            raise RuntimeError(f"axe {' '.join(args)}: {text.strip()[:300]}")
        return r

    def clear_quarantine(self):
        tmp = os.environ.get("TMPDIR", "/tmp")
        for root, _dirs, files in os.walk(tmp):
            if "axe-hid" not in root:
                continue
            for name in files:
                if name.endswith(".quarantine.json"):
                    try:
                        os.remove(os.path.join(root, name))
                    except OSError:
                        pass

    def tree(self):
        r = self.axe("describe-ui", check=False)
        try:
            return json.loads(r.stdout)
        except json.JSONDecodeError:
            return []

    def elements(self):
        out = []

        def walk(node):
            if isinstance(node, list):
                for n in node:
                    walk(n)
                return
            if not isinstance(node, dict):
                return
            frame = node.get("frame") or {}
            out.append({
                "label": (node.get("AXLabel") or node.get("label") or "").strip(),
                "value": (node.get("AXValue") or node.get("value") or "") if isinstance(node.get("AXValue") or node.get("value") or "", str) else "",
                "id": node.get("AXUniqueId") or node.get("identifier") or "",
                "type": node.get("type") or node.get("role") or "",
                "x": frame.get("x", 0), "y": frame.get("y", 0), "w": frame.get("width", 0), "h": frame.get("height", 0),
            })
            for key in ("children", "AXChildren"):
                walk(node.get(key) or [])

        walk(self.tree())
        return out

    def find(self, *labels, contains=False, types=None):
        for el in self.elements():
            if types and not any(t.lower() in el["type"].lower() for t in types):
                continue
            for label in labels:
                hay = [el["label"], el["id"], el["value"]]
                if any(h == label or (contains and label.lower() in h.lower()) for h in hay if h):
                    if el["w"] > 0 and el["h"] > 0:
                        return el
        return None

    def wait(self, *labels, timeout=15, contains=False, types=None):
        end = time.time() + timeout
        while time.time() < end:
            el = self.find(*labels, contains=contains, types=types)
            if el:
                return el
            time.sleep(0.7)
        return None

    def tap_xy(self, x, y):
        self.axe("tap", "-x", str(int(x)), "-y", str(int(y)))

    def tap(self, *labels, timeout=15, contains=False, types=None, optional=False):
        el = self.wait(*labels, timeout=timeout, contains=contains, types=types)
        if not el:
            if optional:
                return False
            raise RuntimeError(f"not found: {labels}")
        self.tap_xy(el["x"] + el["w"] / 2, el["y"] + el["h"] / 2)
        time.sleep(0.8)
        return True

    def long_press(self, el, seconds=0.9):
        x, y = int(el["x"] + el["w"] / 2), int(el["y"] + el["h"] / 2)
        self.axe("touch", "-x", str(x), "-y", str(y), "--down", "--up", "--delay", str(seconds))
        time.sleep(1.2)

    def type(self, text):
        self.axe("type", text)
        time.sleep(0.5)

    def back(self):
        if not self.tap("Back", timeout=2, optional=True):
            self.axe("gesture", "swipe-from-left-edge", check=False)
        time.sleep(1.2)

    def appearance(self, mode):
        self.run("xcrun", "simctl", "ui", self.udid, "appearance", mode)
        time.sleep(1.8)

    def png(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.run("xcrun", "simctl", "io", self.udid, "screenshot", "--type=png", path, check=True)

    # Steps and screenshots ---------------------------------------------------------------------------------------------

    def snap(self, flow, name, dark=True):
        """Screenshot the current screen in light and (by default) dark appearance."""
        base = os.path.join(self.out, flow)
        self.png(os.path.join(base, f"{name} (light).png"))
        if dark:
            self.appearance("dark")
            self.png(os.path.join(base, f"{name} (dark).png"))
            self.appearance("light")
        self.log.append(f"📸 {flow}/{name}")

    def step(self, name, fn):
        self.step_no += 1
        tag = f"{self.step_no:02d}-{name}"
        print(f"→ {tag}", flush=True)
        ok = True
        try:
            fn()
        except Exception as e:  # noqa: BLE001 - keep going, record what happened
            ok = False
            print(f"  ✗ {tag}: {e}", flush=True)
            self.log.append(f"✗ {tag}: {e}")
        try:
            self.png(os.path.join(self.debug, f"{tag}.png"))
            with open(os.path.join(self.debug, f"{tag}.json"), "w") as f:
                json.dump(self.elements(), f, ensure_ascii=False, indent=1)
        except Exception as e:  # noqa: BLE001
            print(f"  (debug capture failed: {e})")
        return ok

    def dismiss_alerts(self):
        for label in ("Allow", "OK", "Not Now", "Don’t Allow", "Don't Allow", "Later", "Continue"):
            if self.tap(label, timeout=1, optional=True):
                print(f"  dismissed alert: {label}")


def main():
    udid, phone, code, out = sys.argv[1:5]
    s = Sim(udid, out)
    s.appearance("light")
    s.run("xcrun", "simctl", "terminate", udid, BUNDLE)
    s.run("xcrun", "simctl", "launch", udid, BUNDLE, "--ui-test", check=True)
    time.sleep(6)

    # Login ---------------------------------------------------------------------------------------------------------------
    def welcome():
        s.wait("Start Messaging", timeout=40)
        s.snap("00 Login", "01 Welcome")
        for _ in range(3):
            s.tap("Start Messaging", timeout=5, optional=True)
            time.sleep(2.5)
            if not s.find("Start Messaging"):
                break
    s.step("welcome", welcome)

    def phone_entry():
        s.dismiss_alerts()
        field = s.wait("Phone Number", "Your phone number", timeout=20, contains=True)
        s.snap("00 Login", "02 Phone number", dark=False)
        # The country code defaults to the device region (+1). Clear it and type the whole number there:
        # the app splits off the 999 test code and moves the rest into the number field.
        code_field = s.find("Country Code", contains=True)
        if code_field:
            s.tap_xy(code_field["x"] + code_field["w"] / 2, code_field["y"] + code_field["h"] / 2)
        elif field:
            s.tap_xy(40, field["y"] + field["h"] / 2)
        else:
            s.tap_xy(40, 318)
        time.sleep(0.6)
        for _ in range(5):
            s.axe("key", "42", check=False)  # Delete
        s.type(phone[:3])
        number = s.find("Phone number", contains=False)
        if number:
            s.tap_xy(number["x"] + number["w"] / 2, number["y"] + number["h"] / 2)
        s.type(phone[3:])
        time.sleep(1)
        for el in s.elements():
            if el["type"] == "TextField":
                print(f"  field {el['label']!r} = {el['value']!r}")
        time.sleep(1)
        s.snap("00 Login", "03 Phone number filled", dark=False)
        if not s.tap("Next", "Continue", timeout=4, optional=True):
            s.axe("key", "40", check=False)  # Return
    s.step("phone", phone_entry)

    def code_entry():
        time.sleep(3)
        s.dismiss_alerts()
        s.snap("00 Login", "04 Code", dark=False)
        # Press the on-screen keypad, checking that digits land, then the last one submits.
        for i, digit in enumerate(code):
            s.tap(digit, timeout=5, types=["Button"])
            time.sleep(0.4)
            if i == len(code) - 2:
                s.png(os.path.join(s.debug, "03b-code-before-last-digit.png"))
        time.sleep(6)
        texts = [e["label"] for e in s.elements() if e["type"] in ("StaticText", "Heading") and e["label"]]
        print("  after code:", texts[:8])
    s.step("code", code_entry)

    def sign_up():
        # A new account asks for a name first.
        if s.wait("Your Info", "First name", "First Name", timeout=8, contains=True):
            s.snap("00 Login", "05 Your info", dark=False)
            s.tap("First name", "First Name", contains=True, timeout=3, optional=True)
            s.type("Sam")
            if s.tap("Last name", "Last Name", contains=True, timeout=3, optional=True):
                s.type("Carter")
            s.tap("Continue", "Next", "Done", timeout=4, optional=True)
            time.sleep(5)
            s.tap("Accept", "Agree", "Continue", timeout=4, optional=True)
    s.step("sign-up", sign_up)

    def chat_list():
        for _ in range(3):
            s.dismiss_alerts()
            time.sleep(1)
        if not s.wait("Chats", timeout=40):
            raise RuntimeError("chat list did not appear")
        time.sleep(5)  # avatars and previews load
        s.dismiss_alerts()
        s.snap("01 Chats", "01 Chat list")
    s.step("chat-list", chat_list)

    # Chats ---------------------------------------------------------------------------------------------------------------
    def open_chat(title, shot, contains=True):
        def run():
            s.tap(title, contains=contains, timeout=10)
            time.sleep(3)
            s.snap("01 Chats", shot)
        return run

    s.step("private-chat", open_chat("Alex Dean", "02 Private chat"))

    def composer():
        s.tap("Message", "Text Field", contains=False, timeout=6)
        time.sleep(1.5)
        s.snap("01 Chats", "03 Composer with keyboard")
        s.type("Looks great, shipping it today 🚀".encode("ascii", "ignore").decode())
        time.sleep(1)
        s.snap("01 Chats", "04 Composer with text")
    s.step("composer", composer)

    def emoji_panel():
        s.tap("Stickers", "Emoji", "Stickers and Emoji", "Input Mode", contains=True, timeout=5)
        time.sleep(2.5)
        s.snap("01 Chats", "05 Emoji and stickers panel")
    s.step("emoji-panel", emoji_panel)

    def attach_menu():
        s.tap("Attach", "Attachment", "Attach Media", contains=True, timeout=5)
        time.sleep(3)
        s.dismiss_alerts()
        s.snap("01 Chats", "06 Attachment menu")
        s.axe("gesture", "swipe-from-top-edge", check=False)
        s.tap("Close", "Cancel", timeout=2, optional=True)
    s.step("attach-menu", attach_menu)

    def context_menu():
        el = s.wait("Check build 214", "Fixed", contains=True, timeout=5)
        if not el:
            raise RuntimeError("message bubble not found")
        s.long_press(el)
        time.sleep(1.5)
        s.snap("01 Chats", "07 Message context menu")
        s.axe("tap", "-x", "30", "-y", "120", check=False)
        time.sleep(1)
    s.step("context-menu", context_menu)

    def peer_profile():
        s.tap("Alex Dean", contains=True, timeout=5)
        time.sleep(3)
        s.snap("01 Chats", "08 Contact profile")
        s.back()
        s.back()
    s.step("contact-profile", peer_profile)

    s.step("group-chat", open_chat("Almaty Hiking Crew", "09 Group chat"))

    def group_info():
        s.tap("Almaty Hiking Crew", contains=True, timeout=5)
        time.sleep(3)
        s.snap("01 Chats", "10 Group info")
        s.back()
        s.back()
    s.step("group-info", group_info)

    s.step("channel", open_chat("Design Digest", "11 Channel"))

    def channel_info():
        s.tap("Design Digest", contains=True, timeout=5)
        time.sleep(3)
        s.snap("01 Chats", "12 Channel info")
        s.back()
        s.back()
    s.step("channel-info", channel_info)

    def search():
        s.tap("Search", contains=False, timeout=5)
        time.sleep(2)
        s.snap("01 Chats", "13 Search")
        s.type("design")
        time.sleep(3)
        s.snap("01 Chats", "14 Search results")
        s.tap("Cancel", "Close", timeout=3, optional=True)
    s.step("search", search)

    with open(os.path.join(out, "_debug", "log.txt"), "w") as f:
        f.write("\n".join(s.log))
    print("\n".join(s.log))


if __name__ == "__main__":
    main()
