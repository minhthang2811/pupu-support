"""Build the site's pictures, fonts and postcard words from the app's repo.

usage: python3 tools/build_assets.py ../pupu

Needs Pillow, numpy, opencv-python, fonttools, brotli and segno. Nothing here runs on GitHub
Pages: the results are committed. Run it again when the app's art, its store
screenshots or a postcard's words change.
"""
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import segno
from fontTools import subset
from PIL import Image, ImageDraw, ImageFilter

APP = Path(sys.argv[1]).resolve()
SITE = Path(__file__).resolve().parent.parent
IMG = SITE / "assets/img"
CAT = APP / "Pupu/Resources/Assets.xcassets"
LOOPS = APP / "Pupu/Resources/Animations"
STORE = "https://apps.apple.com/app/id6815164911"

HOURS = ["morning", "afternoon", "evening", "night"]
POSTCARDS = ["hoian", "sapa", "halong", "dalat", "hue", "saigon", "cafe",
             "fuji", "paris", "iceland", "aurora", "moon"]
# The poses the pages use. Each is a loop, and a still for Reduce Motion.
POSES = ["wave", "clap", "cheer", "backpack", "postcard", "sleep", "watering",
         "write", "goodnight", "letter", "plan"]
PLANTS = ["sunflower", "tulip", "lotus", "apricot", "hydrangea", "rose",
          "lavender", "strawberry", "peach", "daisy", "moonflower", "toadstool"]
GUESTS = ["cat", "duckling", "hedgehog", "redpanda", "bunny", "snail"]
STICKERS = ["bubbletea", "gramophone", "narwhal", "hoianlantern", "rocket",
            "goldenbone", "strawberry", "unicorn", "banhmi", "hotairballoon",
            "origami", "nonla"]


def art(kind, name):
    folder = CAT / kind / f"{name}.imageset"
    return Image.open(next(p for p in folder.iterdir() if p.suffix != ".json"))


def webp(im, path, q=80):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=q, method=6)


# Every painting has its own sun or moon. Side by side that is three of them,
# so the outer two are painted over with the sky just beside them:
# (painting, hour): (centre, radii, where the sky is taken from).
EXTRA_SUNS = {
    ("todo", "morning"): ((822, 640), (44, 36), (0, -84)),
    ("me", "morning"): ((236, 598), (42, 30), (0, -72)),
    ("todo", "evening"): ((830, 654), (46, 36), (0, -84)),
    ("me", "evening"): ((236, 596), (44, 30), (0, -72)),
    ("todo", "night"): ((790, 232), (66, 66), (-150, 10)),
    ("me", "night"): ((240, 240), (62, 62), (140, 0)),
}


def painting(place, hour):
    im = cv2.imread(str(APP / f"assets/generated/world/world-{place}-{hour}.jpg"))
    if (place, hour) in EXTRA_SUNS:
        (cx, cy), (rx, ry), (dx, dy) = EXTRA_SUNS[place, hour]
        x, y = cx + dx, cy + dy
        sky = im[y - ry:y + ry, x - rx:x + rx]
        mask = np.zeros(sky.shape[:2], "uint8")
        cv2.ellipse(mask, (rx, ry), (rx - 3, ry - 3), 0, 0, 360, 255, -1)
        im = cv2.seamlessClone(sky, im, mask, (cx, cy), cv2.NORMAL_CLONE)
    return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))


def panorama(hour, fade=220):
    """The to-do, today and Pupu paintings as one valley, the middle one
    feathered into its neighbours (as store/media/build.py does)."""
    left, mid, right = (painting(p, hour) for p in ("todo", "today", "me"))
    w, h = mid.size
    step = w - fade
    out = Image.new("RGB", (2 * step + w, h))
    out.paste(left, (0, 0))
    out.paste(right, (2 * step, 0))
    ramp = np.ones(w)
    ramp[:fade] = np.linspace(0, 1, fade)
    ramp[-fade:] = np.linspace(1, 0, fade)
    mask = Image.fromarray(np.tile((ramp * 255).astype("uint8"), (h, 1)))
    out.paste(mid, (step, 0), mask)
    return out


def valleys():
    panos = {}
    for hour in HOURS:
        pano = panos[hour] = panorama(hour)
        w, h = pano.size
        wide = pano.crop((0, 0, w, int(h * .80)))  # mostly sky: words go there
        webp(wide.resize((2200, round(wide.height * 2200 / w)), Image.LANCZOS),
             IMG / f"valley/{hour}-wide.webp", 62)
        tall = Image.open(APP / f"assets/generated/world/world-today-{hour}.jpg")
        webp(tall.convert("RGB").resize((900, 1350), Image.LANCZOS),
             IMG / f"valley/{hour}-tall.webp", 62)
        # The same valley on a phone, where the day is read top to bottom.
        band = tall.convert("RGB").crop((0, 390, 1024, 870))
        webp(band.resize((860, 403), Image.LANCZOS), IMG / f"valley/{hour}-band.webp", 66)

    # One valley, one day: a quarter of the panorama at each hour.
    w, h = panos["morning"].size
    day = panos["morning"].copy()
    fade, quarter = 170, w // 4
    for i, hour in enumerate(HOURS[1:], 1):
        ramp = np.zeros(w)
        ramp[i * quarter + fade // 2:] = 1
        ramp[i * quarter - fade // 2:i * quarter + fade // 2] = np.linspace(0, 1, fade)
        mask = Image.fromarray(np.tile((ramp * 255).astype("uint8"), (h, 1)))
        day.paste(panos[hour], (0, 0), mask)
    day = day.crop((0, int(h * .16), w, int(h * .74)))
    webp(day.resize((2200, round(day.height * 2200 / w)), Image.LANCZOS),
         IMG / "valley/day.webp", 66)


def pupu():
    out = IMG / "pupu"
    out.mkdir(parents=True, exist_ok=True)
    for pose in POSES:
        shutil.copy(LOOPS / f"pupu-{pose}.webp", out / f"{pose}.webp")
        still = art("Mascot", f"pupu-{pose}").convert("RGBA")
        still.thumbnail((420, 420), Image.LANCZOS)
        webp(still, out / f"{pose}-still.webp", 84)


def small_things():
    for kind, prefix, names, size in [("Garden", "plant", PLANTS, 240),
                                      ("Garden", "guest", GUESTS, 240),
                                      ("Collectibles", "item", STICKERS, 200)]:
        for name in names:
            im = art(kind, f"{prefix}-{name}").convert("RGBA")
            im.thumbnail((size, size), Image.LANCZOS)
            webp(im, IMG / f"things/{prefix}-{name}.webp", 82)


def postcards():
    """The pictures, a link preview for each, and the words from the app."""
    words = {lang: json.loads((APP / f"Pupu/Resources/Localization/{lang}.json").read_text())
             for lang in ("en", "vi")}
    data = []
    for name in POSTCARDS:
        photo = art("Postcards", f"postcard-{name}").convert("RGB")
        webp(photo.resize((840, 560), Image.LANCZOS), IMG / f"postcards/{name}.webp", 74)

        # 1200x630, what Messages, Zalo and X show. No words: it is shared in
        # two languages.
        card = Image.new("RGB", (1200, 630), "#FFFDF9")
        inner = photo.resize((1152, 768), Image.LANCZOS).crop((0, 93, 1152, 675))
        card.paste(inner, (24, 24))
        (IMG / "share").mkdir(exist_ok=True)
        card.save(IMG / f"share/{name}.jpg", quality=80, optimize=True, progressive=True)

        data.append({"id": name, **{
            lang: {"place": words[lang][f"postcard.{name}.place"],
                   "note": words[lang][f"postcard.{name}.note"]} for lang in words}})
        for lang, folder in (("en", SITE / "card"), ("vi", SITE / "vi/card")):
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{name}.html").write_text(
                f"---\nlayout: card\nlang: {lang}\ncard: {name}\n---\n")
    (SITE / "_data/postcards.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def screenshots():
    for lang, locale in (("en", "en-US"), ("vi", "vi")):
        for f in sorted((APP / "store/screenshots" / locale).glob("*.png")):
            im = Image.open(f).convert("RGB")
            webp(im.resize((560, round(im.height * 560 / im.width)), Image.LANCZOS),
                 IMG / f"shots/{lang}-{f.name[:2]}.webp", 78)
        head = Image.open(APP / f"store/creative/header-{locale}.png").convert("RGB")
        # Close in on Pupu and the words, so they read in a chat bubble.
        head.crop((870, 250, 2970, 1352)).resize((1200, 630), Image.LANCZOS).save(
            IMG / f"share/home-{lang}.jpg", quality=82, optimize=True, progressive=True)


def icon_and_code():
    icon = next((CAT / "AppIcon.appiconset").glob("*.png"))
    im = Image.open(icon).convert("RGB")
    im.resize((180, 180), Image.LANCZOS).save(IMG / "apple-touch-icon.png", optimize=True)
    big = im.resize((192, 192), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (768, 768))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 767, 767), 172, fill=255)
    big.putalpha(mask.resize((192, 192), Image.LANCZOS))
    big.save(IMG / "icon.png", optimize=True)
    segno.make(STORE, error="m").save(IMG / "qr.svg", border=0, dark="#2E2433", light=None,
                                     svgclass=None, lineclass=None, omitsize=True)


def fonts():
    for weight in ("SemiBold", "Bold"):
        opts = subset.Options(flavor="woff2", layout_features=["*"])
        font = subset.load_font(str(APP / f"Pupu/Resources/Fonts/Mali-{weight}.ttf"), opts)
        s = subset.Subsetter(opts)
        s.populate(unicodes=[*range(0x20, 0x7F), *range(0xA0, 0x180), 0x1A0, 0x1A1, 0x1AF, 0x1B0,
                             *range(0x300, 0x32A), *range(0x1EA0, 0x1EFA), 0x2013, 0x2014,
                             0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20AB])
        s.subset(font)
        subset.save_font(font, str(SITE / f"assets/fonts/mali-{weight.lower()}.woff2"), opts)
    shutil.copy(APP / "Pupu/Resources/Fonts/Mali-OFL.txt", SITE / "assets/fonts/OFL.txt")


STEPS = (valleys, pupu, small_things, postcards, screenshots, icon_and_code, fonts)

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for step, result in [(s, pool.submit(s)) for s in STEPS]:
            result.result()
            print("done:", step.__name__)
