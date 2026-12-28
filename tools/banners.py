"""Header art for the custom screens: one titled pixel banner per menu."""
import io, json, random
from PIL import Image, ImageDraw, ImageFont

W, H = 256, 40

TITLES = {"BuildBattleMenu": "BUILD BATTLE", "SgMenu": "SURVIVAL GAMES", "SpleefMenu": "SPLEEF",
          "PillarsMenu": "PILLARS", "PlotSelectMenu": "PICK A PLOT", "VoteMenu": "RATE THE BUILD",
          "MinigameHubMenu": "MINIGAMES", "Wardrobe": "CRATES", "CosmeticsMenu": "COSMETICS",
          "FishermanMenu": "THE POND", "BoardMenu": "STANDINGS", "LeaderboardMenu": "RANKED",
          "LeaderboardHubMenu": "LEADERBOARDS", "Browser": "COURSES", "Board": "COURSE TIMES",
          "Global": "RACE RECORDS", "StatsMenu": "YOUR STATS", "InfoMenu": "MENU",
          "QueueMenu": "MATCHMAKING", "DuelSetupMenu": "DUEL", "LengthMenu": "SERIES LENGTH",
          "EditorHubMenu": "EDITORS", "KitSelectMenu": "KIT EDITOR", "KitAdminMenu": "KIT ADMIN",
          "KitEditMenu": "EDIT KIT", "KitRulesMenu": "KIT RULES", "PriceListMenu": "CATCH LIST",
          "Club": "MONKEY CLUB", "Bets": "SPECTATOR BETS", "Weekly": "KIT OF THE WEEK",
          "Roulette": "MINIGAME ROULETTE", "Ghosts": "GHOST DUELS", "Clans": "CLAN WARS",
          "Pets": "PET MONKEY", "Events": "SPAWN EVENTS", "Recap": "WEEKLY RECAP"}

# (words in the screen name, sky top, sky bottom, accent, emblem)
THEMES = [
    (("Club", "SeasonPass", "Pets", "Emotes", "Peddler", "Events", "Shacks", "Recap", "Titles", "Clans"),
     "2f2408", "8a6a12", "ffe25a", "banana"),
    (("FightReport", "Nemesis", "Bounties", "Ghosts", "Weekly", "Roulette", "Bets"),
     "2a0f2e", "7a2450", "ff9ac4", "sword"),
    (("Fish", "Shop", "Quest", "Upgrade", "Price", "Confirm"), "0d3352", "1d7a8c", "7ef0d8", "fish"),
    (("Wardrobe", "Cosmetics"), "2b1650", "7a3790", "ffd264", "gem"),
    (("Sg", "Spleef", "Pillars", "Build", "Plot", "Vote", "Minigame"), "143a2a", "2f8150", "c8f270", "block"),
    (("Race", "Board", "Browser", "Global", "Parkour", "Practice", "Difficulty", "Tier",
      "Challenge", "Leaderboard", "Stats"), "3a1f12", "a0562a", "ffcf73", "cup"),
    (("Kit", "Duel", "Queue", "Length", "Editor"), "3f1220", "8f2c36", "ff9a70", "sword"),
    ((), "17233f", "34508a", "8fd0ff", "crown")]

EMBLEMS = {
    "banana": ["........##", ".......##.", "......###.", ".....#o#..", "#..##o##..", "##ooo##...", ".######...", "..####...."],
    "fish": ["..........", "...####..#", "..######.#", ".#o#######", ".#########", "..######.#", "...####..#", ".........."],
    "gem": ["..######..", ".#oo#####.", "##o#######", "##########", ".########.", "..######..", "...####...", "....##...."],
    "block": ["..######..", ".#oooooo#.", "##########", "##..##..##", "##########", "##..##..##", "##########", ".########."],
    "cup": ["##########", "#.#o####.#", "#.#o####.#", ".########.", "...####...", "....##....", "...####...", "..######.."],
    "sword": [".......###", "......#o##", ".....#o##.", "#...#o##..", "##.#o##...", ".####.....", "..##......", "##..#....."],
    "crown": ["..........", "#...##...#", "##.####.##", "###o##o###", "##########", "##########", ".########.", ".........."]}


def build(files, screens):
    font = ImageFont.load_default(size=10)
    providers = []
    for index, screen in enumerate(screens):
        theme = next((t for t in THEMES if any(w in screen for w in t[0])), THEMES[-1])
        _, top, bottom, accent, emblem = theme
        a, b = bytes.fromhex(top), bytes.fromhex(bottom)
        rng = random.Random(screen)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for y in range(2, H - 2):
            t = y / H
            d.line((2, y, W - 3, y), fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,))
        for _ in range(45):
            d.point((rng.randrange(4, W - 4), rng.randrange(4, H - 14)), fill="#" + accent)
        y = H - 9
        for x in range(2, W - 2, 4):
            y = min(H - 4, max(H - 14, y + rng.choice([-2, 0, 2])))
            d.rectangle((x, y, min(x + 3, W - 3), H - 3), fill="#0c1322")
        d.rectangle((0, 0, W - 1, H - 1), outline="#0a0f1c", width=2)
        d.rectangle((2, 2, W - 3, H - 3), outline="#" + accent)
        for x in (0, W - 6):
            for cy in (0, H - 6):
                d.rectangle((x, cy, x + 5, cy + 5), fill="#" + accent, outline="#0a0f1c")
        for x in (12, W - 32):
            for row, line in enumerate(EMBLEMS[emblem]):
                for col, c in enumerate(line):
                    if c != ".":
                        px, py = x + 2 * col, 11 + 2 * row
                        d.rectangle((px, py, px + 1, py + 1), fill="#ffffff" if c == "o" else "#" + accent)
        title = TITLES.get(screen, "".join(" " + c if c.isupper() else c
                                           for c in screen.removesuffix("Menu")).strip().upper())
        # Render small, then double with hard edges so it reads as pixel lettering.
        mask = Image.new("1", (int(font.getlength(title)) + 24, 16), 0)
        ImageDraw.Draw(mask).text((1, 0), title, font=font, fill=1)
        mask = mask.crop(mask.getbbox())
        scale = 2 if mask.width * 2 <= W - 80 else 1
        mask = mask.resize((mask.width * scale, mask.height * scale), Image.NEAREST)
        at = ((W - mask.width) // 2, (H - mask.height) // 2)
        im.paste(Image.new("RGBA", mask.size, "#0a0f1c"), (at[0] + scale, at[1] + scale), mask)
        im.paste(Image.new("RGBA", mask.size, "#ffffff"), at, mask)
        out = io.BytesIO()
        im.save(out, "PNG")
        files[f"assets/guild/textures/font/banner_{index}.png"] = out.getvalue()
        providers.append(dict(type="bitmap", file=f"guild:font/banner_{index}.png", ascent=8, height=H,
                              chars=[chr(0xe400 + index)]))
    files["assets/guild/font/banner.json"] = json.dumps(dict(providers=providers)).encode()
