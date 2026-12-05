# Mock chats for Telegram's TEST servers, used to take reference screenshots.
# Fictional people; photos are from Unsplash (free under the Unsplash License).

ME = "me"

# key: (phone offset, first name, last name, bio, Unsplash photo id)
ACCOUNTS = {
    "me":   (1, "Sam", "Carter", "Product designer", "HIik8xvKkcI"),
    "alex": (2, "Alex", "Dean", "iOS developer", "7YVZYZeITc8"),
    "nick": (3, "Nick", "Belov", "Product manager", "o0WJ8AlIPJE"),
    "maya": (4, "Maya", "Chen", "Weekend hiker", "PmLxiS1uhbA"),
    "sara": (5, "Sara", "Kim", "Coffee first", "sdRi6boBozA"),
    "tom":  (6, "Tom", "Hayes", "Mountains and maps", "WPAdunoEOVk"),
    "dan":  (7, "Dan", "Ortiz", "Driver of the crew", "CtzyXcst9EQ"),
}

# Played in order: the last chat ends up at the top of the chat list.
# Message fields: from, text, photo (Unsplash id), geo (lat, lon), poll {question, options, votes},
# label / reply_to, react {account: emoji}, unread (from this message on, `me` has not read the chat).
SCENES = [
    {
        "type": "channel", "key": "gaming", "title": "Pixel Arena", "about": "Games, deals and community events.",
        "owner": "tom", "members": ["me", "dan"], "photo": "LB4SoQkmWGc",
        "messages": [
            {"from": "tom", "photo": "JDthRtPhlNA", "text": "Weekend sale is live: up to 70% off indie games 🎮"},
            {"from": "tom", "text": "Patch notes for our community server: new map, spawn bug fixed, ranked season starts Monday."},
            {"from": "tom", "text": "Friday night tournament: sign-ups close Thursday. Who's in?", "unread": True},
        ],
    },
    {
        "type": "channel", "key": "tech", "title": "Tech Daily", "about": "Short tech news, every morning.",
        "owner": "alex", "members": ["me", "nick"], "photo": "vsfFMST5PCw",
        "messages": [
            {"from": "alex", "photo": "it5qP0RipL4", "text": "This week: on-device AI gets faster, browsers add new privacy features, and a big week for open source."},
            {"from": "alex", "text": "Quick tip: keep your laptop battery between 20% and 80% when you can. It lasts longer."},
            {"from": "alex", "poll": {"question": "What's your main code editor?", "options": ["VS Code", "Xcode", "JetBrains", "Something with AI built in"],
                                      "votes": {"me": 1, "nick": 3}}},
            {"from": "alex", "text": "Tomorrow: a short guide to cleaning up your home screen.", "unread": True},
        ],
    },
    {
        "type": "channel", "key": "design", "title": "Design Digest", "about": "UI, UX and product design. Curated daily.",
        "owner": "maya", "members": ["me", "nick", "alex"], "photo": "B-38dDFfJPI",
        "messages": [
            {"from": "maya", "photo": "M9TYh942ILc", "text": "Liquid Glass, one year later: where translucency helps, and where it hurts readability."},
            {"from": "maya", "text": "Tip: test your UI at the largest Dynamic Type size. Most layouts break one step before it."},
            {"from": "maya", "poll": {"question": "Do you still design in static mockups?", "options": ["Yes, always", "Prototypes in code now", "A bit of both"],
                                      "votes": {"me": 2, "nick": 0, "alex": 1}}},
        ],
    },
    {
        "type": "private", "with": "nick",
        "messages": [
            {"from": "nick", "text": "Morning! Can we move the design review to 3pm?"},
            {"from": "me", "text": "Sure, works for me"},
            {"from": "nick", "text": "Great. Please bring the updated chat list mockups"},
            {"from": "me", "text": "Will do. I also have two options for the empty state", "react": {"nick": "👍"}},
            {"from": "nick", "text": "Perfect, let's decide there"},
        ],
    },
    {
        "type": "group", "key": "hiking", "title": "Almaty Hiking Crew 🏔",
        "owner": "maya", "members": ["me", "sara", "tom", "dan", "alex"], "photo": "q3Gr8NOnIXY",
        "messages": [
            {"from": "maya", "text": "Who's in for Big Almaty Lake this Saturday?"},
            {"from": "tom", "text": "I'm in! Weather looks clear ☀️"},
            {"from": "sara", "text": "Count me in. Can someone give me a ride?"},
            {"from": "dan", "text": "I have 2 free seats, leaving at 7:30 from Abay Ave", "label": "ride"},
            {"from": "sara", "text": "Perfect, thank you! 🙏", "reply_to": "ride", "react": {"dan": "❤"}},
            {"from": "maya", "photo": "3XuC2-S9u7Q", "text": "The view from last time. Bring warm layers, it's cold up there",
             "react": {"tom": "🔥", "me": "😍", "sara": "😍"}},
            {"from": "maya", "poll": {"question": "Start time?", "options": ["7:00", "7:30", "8:00"],
                                      "votes": {"tom": 1, "sara": 1, "dan": 1, "me": 1}}},
            {"from": "tom", "geo": (43.0507, 76.9853)},
            {"from": "tom", "text": "Meeting point is the trailhead parking"},
            {"from": "me", "text": "See you all there!"},
            {"from": "dan", "photo": "d3kEmOXi1X8", "text": "Snow is already on the peaks", "unread": True},
            {"from": "sara", "text": "Don't forget the thermos ☕"},
        ],
    },
    {
        "type": "private", "with": "alex",
        "messages": [
            {"from": "alex", "text": "Hey, the new build is on TestFlight 🚀"},
            {"from": "me", "text": "Nice! Does it have the new onboarding?"},
            {"from": "alex", "text": "Yep, plus the dark mode fixes you asked for"},
            {"from": "alex", "text": "One thing: the glass tab bar drops frames on older devices"},
            {"from": "me", "text": "Can we fall back to a solid background there?", "label": "fallback"},
            {"from": "alex", "text": "On it, will ping you in an hour", "reply_to": "fallback"},
            {"from": "alex", "text": "Fixed ✅ Check build 214", "unread": True},
        ],
    },
]
