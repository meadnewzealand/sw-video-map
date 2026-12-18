"""Builds the South Waikato StoryMap draft from sw_data, using the ArcGIS API for Python.

build_story(story, webmap_item) fills an empty StoryMap. Map tours can't be created
by the Python API, so the two tours are left as clearly marked builder steps.
"""
import math

from arcgis.apps.storymap import (
    Button, Image, Scales, Separator, Sidecar, Swipe, Text, TextStyles, Themes, Timeline,
)
from arcgis.apps.storymap import Map as StoryMapMap
from arcgis.apps.storymap.story_content import SidecarSlide, TimelineEvent

import sw_data as d

PT = {p[0]: p for p in d.POINTS}  # id -> point tuple

import os
import tempfile

import requests
from arcgis.apps.storymap import _utils as _sm_utils
from arcgis.apps.storymap.story import StoryMap as _StoryMap

# ---------- library patches (safe to re-import) -----------------------------------
# 1. The library downloads each web image to read its size, with no timeout and the
#    default python-requests user agent (Wikimedia refuses that). Fetch once with a
#    timeout and a proper user agent, cache the result, and fall back to the library's
#    default size if the image can't be read. Step 4 uses the same cache.
_original_dims = getattr(_sm_utils, "_sw_original_dims", _sm_utils.get_image_dimensions)
_sm_utils._sw_original_dims = _original_dims

HEADERS = {"User-Agent": "SW-StoryMap-PoC/1.1 (South Waikato District Council tourism prototype)"}
_PROBES = {}


def probe_image(url, timeout=20):
    """Fetch an image once. Returns (ok, note, (width, height) or None). Cached per URL."""
    if url in _PROBES:
        return _PROBES[url]
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        ctype = r.headers.get("Content-Type", "")
        if r.status_code != 200:
            result = (False, f"HTTP {r.status_code}", None)
        elif not ctype.startswith("image"):
            result = (False, f"not an image ({ctype or 'no type'})", None)
        else:
            suffix = os.path.splitext(url.split("?")[0])[1] or ".img"
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
                f.write(r.content)
            try:
                dims = _original_dims(f.name)
            except Exception:
                dims = None
            finally:
                os.remove(f.name)
            result = (True, "ok" if dims else "ok (size unreadable, default used)", dims)
    except Exception as e:
        result = (False, type(e).__name__, None)
    _PROBES[url] = result
    return result


def _safe_image_dimensions(source):
    if isinstance(source, str) and source.startswith(("http://", "https://")):
        return probe_image(source)[2]
    try:
        return _original_dims(source)
    except Exception:
        return None


_sm_utils.get_image_dimensions = _safe_image_dimensions

# 2. Creating a story asks storymaps.arcgis.com for the current StoryMaps version and
#    fails with no internet. The library already has a fallback table of Enterprise
#    versions (_utils.get_version); use it when the call fails, so Portal on an
#    internal network works too.
_original_keywords = getattr(_StoryMap, "_sw_original_keywords", _StoryMap._get_keywords)
_StoryMap._sw_original_keywords = _original_keywords


def _keywords_with_fallback(self, draft):
    try:
        return _original_keywords(self, draft)
    except Exception:
        import arcgis
        version = _sm_utils.get_version(self)
        return ",".join([
            "arcgis-storymaps", "StoryMap", "Web Application", "smstatusdraft",
            f"smversiondraft:{version}", "python-api",
            f"smeditorapp:python-api-{arcgis.__version__}", f"smdraftresourceid:{draft}",
        ])


_StoryMap._get_keywords = _keywords_with_fallback


# ---------- small helpers ---------------------------------------------------------
def h2(t):
    return Text(t, TextStyles.HEADING)


def h3(t):
    return Text(t, TextStyles.SUBHEADING)


def p(t):
    return Text(t, TextStyles.PARAGRAPH)


def quote(t):
    return Text(t, TextStyles.QUOTE)


def builder_step(t):
    """A visible note telling the editor what to finish by hand in the builder."""
    return Text(f"<strong>[BUILDER STEP]</strong> {t}", TextStyles.QUOTE)


# Alt text, captions and map zoom can only be stored once a block is placed in the
# story, so they are queued here and applied at the end of build_story().
_PENDING = []


def img(key, alt, caption=None):
    i = Image(d.IMG[key])
    _PENDING.append(("image", i, alt, caption))
    return i


class _Scale:
    """An exact scale in the shape the library expects from a Scales preset.

    The presets jump by a factor of two (and NEIGHBORHOOD is wrong in 2.4.4), so maps
    could be up to 40% off the intended width. set_viewpoint() reads .value and ["scale"].
    """

    def __init__(self, scale):
        zoom = round(math.log2(591657527.591555 / scale))  # web tiling scheme, zoom 0
        self.value = {"scale": round(scale), "zoom": max(0, min(23, zoom))}

    def __getitem__(self, key):
        return self.value[key]

    def get(self, key, default=None):
        return self.value.get(key, default)


def _scale_for(km, panel_px=700):
    """Scale that shows about km across a ~700 px map panel (0.264583 mm per pixel)."""
    return _Scale(km * 1000 / (panel_px * 0.000264583))


def _apply_pending():
    for kind, obj, *rest in _PENDING:
        if kind == "image":
            alt, caption = rest
            obj.alt_text = alt
            if caption:
                obj.caption = caption
        elif kind == "map":
            extent, km, alt = rest
            obj.set_viewpoint(extent=extent, scale=_scale_for(km))
            obj.alt_text = alt
    _PENDING.clear()


def mercator_extent(lat, lon, km):
    """Square extent (Web Mercator) about km wide around a lat/long point."""
    r = 6378137.0
    x = math.radians(lon) * r
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * r
    half = (km * 1000 / 2) / math.cos(math.radians(lat))
    return {
        "spatialReference": {"wkid": 102100, "latestWkid": 3857},
        "xmin": x - half, "ymin": y - half, "xmax": x + half, "ymax": y + half,
    }


def map_view(webmap_item, lat, lon, km=4, alt="Map"):
    m = StoryMapMap(item=webmap_item)
    _PENDING.append(("map", m, mercator_extent(lat, lon, km), km, alt))
    return m


def at(pid):
    _, name, _, _, _, _, lat, lon, *_ = PT[pid]
    return lat, lon, name


def add_sidecar(story, slides):
    """slides = list of (narrative content list, media)."""
    sc = Sidecar(style="docked-panel")
    story.add(sc)
    sc.slides = [SidecarSlide(content=content, media=media) for content, media in slides]
    return sc


# ---------- the story -------------------------------------------------------------
def build_story(story, webmap, theme=Themes.SUMMIT):
    _PENDING.clear()  # drop anything left over from a failed earlier run
    story.theme(theme)

    # 1. Cover
    cover = story.contents[0]
    cover.title = "We love it here"
    cover.summary = ("Four towns. One mighty river. A spring so clear it looks unreal. "
                     "Welcome to South Waikato.")
    cover.media = img("bluespring", "The Blue Spring, clear blue water over white sand")

    # 2. Welcome to Raukawa country
    story.add(h2("Welcome to Raukawa country"))
    story.add(builder_step("Draft placeholder only. This section is to be written with Raukawa and "
                           "Te Arawa River Iwi before anything is published."))
    story.add(p("Nau mai, haere mai. All of South Waikato sits within the rohe (tribal area) of Raukawa. "
                "Two rivers give that rohe its shape: the Waikato, flowing through its heart, and Te Waihou, "
                "rising from springs near Putāruru. Both are taonga, treasures central to Raukawa identity."))
    story.add(p("As you explore, you'll meet the stories of these rivers, the people who have looked after "
                "them for generations, and the communities who have made this place home since."))
    story.add(img("walkway", "Te Waihou river with native planting"))

    # 3. Getting here
    story.add(h2("Getting here"))
    story.add(p("South Waikato sits right on the road between Auckland and the central North Island. "
                "If you're heading to Rotorua or Taupō, you're already passing through. Here's why you should stop."))
    story.add(builder_step("Check drive times, then add them here (Tīrau from Auckland; Tokoroa from Taupō, "
                           "Rotorua and Hamilton)."))
    story.add(map_view(webmap, -38.18, 175.82, km=75, alt="Map of South Waikato and its four towns"))

    # 4. District highlights tour
    story.add(h2("District highlights"))
    story.add(p("Ten stops, north to south, that are worth pulling over for."))
    story.add(builder_step("Add a Map tour block here: Map tour → Start with a feature service → choose the "
                           "layer 'SW StoryMap – Highlights tour'. Layout: Guided. Title field: name. "
                           "Description field: description. Image URL field: image_url. Alt text: alt_text. "
                           "Attribution: image_credit. Sort by tour_order. Then delete this note."))

    # 5. Tīrau
    story.add(Separator())
    story.add(h2("Tīrau — Refresh in Tīrau"))
    la, lo, _ = at(1)
    add_sidecar(story, [
        ([h3("The corrugated capital"),
          p("By the late 1980s, Tīrau was a small farming town watching traffic speed past to Rotorua and "
            "Taupō. So it got creative, turning corrugated iron, the most Kiwi of building materials, into "
            "buildings you simply have to stop for.")],
         img("tirau", "Giant corrugated-iron sheep and dog buildings in Tīrau")),
        ([h3("Sheep, dog and ram"),
          p("The giant sheep came first in 1994. The dog, home to the visitor centre, followed, then the ram. "
            "Today the whole main street is a gallery of iron art, cafes, antiques and craft shops.")],
         map_view(webmap, la, lo, km=1.5, alt="Map of Tīrau main road")),
        ([h3("Okoroire Hot Springs"),
          p("Five minutes up the road, the 1880s Okoroire Hotel has hot pools tucked in the bush above the "
            "Waihou River.")],
         map_view(webmap, *at(3)[:2], km=3, alt="Map showing Okoroire")),
        ([h3("Something for the kids"),
          p("The pump track at Tīrau Domain, just off the SH1 roundabout, is a great stop to stretch little legs.")],
         img("pumptrack", "Pump track at Tīrau Domain")),
    ])

    # 6. Putāruru and the Blue Spring
    story.add(Separator())
    story.add(h2("Putāruru and the Blue Spring"))
    add_sidecar(story, [
        ([h3("A river is born"),
          p("Te Waihou starts its journey here, and the water is something else. Rain that fell 50 to 100 "
            "years ago surfaces at the Blue Spring so clear and cold it glows blue over white sand.")],
         img("bluespring", "The Blue Spring seen from above")),
        ([h3("Two ways in"),
          p("The 4.7 km Te Waihou Walkway follows the river through farmland and a small gorge. For the short "
            "version, start at Leslie Road: the spring is about 800 m in. For the full walk, start at Whites "
            "Road on State Highway 28 and allow 1.5 hours each way.")],
         map_view(webmap, -38.028, 175.828, km=5, alt="Map of Te Waihou Walkway car parks and the Blue Spring")),
        ([h3("Respect the water"),
          p("Please look, don't touch: swimming at the spring itself is discouraged. You're welcome to swim at "
            "the Whites Road end. Weekday mornings are quietest, and parking is easier.")],
         img("walkway", "Te Waihou Walkway beside the river")),
        ([h3("Back in town"),
          p("Putāruru has a mosaic waterpark and, just south on State Highway 1, the New Zealand Timber Museum.")],
         img("timber", "New Zealand Timber Museum")),
    ])

    # 7. Arapuni
    story.add(Separator())
    story.add(h2("Arapuni — Take it slow, enjoy our village"))
    add_sidecar(story, [
        ([h3("A village built for power"),
          p("Between 1924 and 1929, workers raised the first government-built high dam on the Waikato River. "
            "Locals still call the station the \"Old Workhorse of the Waikato\".")],
         img("powerstation", "Arapuni power station in the gorge")),
        ([h3("The bridge"),
          p("To get to work, they crossed a footbridge strung 54 m above the gorge. Nearly a century later it's "
            "still here: 152 m long, a little bouncy, with the best view of the powerhouse anywhere.")],
         img("bridge", "Arapuni Suspension Bridge across the gorge")),
        ([h3("Jones Landing"),
          p("An easy ride along the river trail brings you to Jones Landing: cliffs, a boat ramp and a swim spot.")],
         map_view(webmap, -38.087, 175.640, km=5, alt="Map from Arapuni village to Jones Landing")),
        ([h3("Before you go"),
          p("From 1 September 2026 the road across Arapuni Dam is closed for about 24–36 months while Mercury "
            "repairs the dam. Trail users between Arapuni and Waipapa Dam need vehicle support. "
            "Check the latest trail updates before you set out.")],
         img("dam", "Arapuni Dam")),
    ])
    story.add(Button(link="https://www.waikatorivertrails.co.nz/news-events/#trail-updates",
                     text="Latest trail updates"))
    story.add(builder_step("Arapuni 1929 vs today swipe: download the 1929 image from "
                           "https://natlib.govt.nz/records/22889673 (check reuse terms), then add a Swipe block "
                           "with it and a modern photo from the same angle."))

    # 8. Tokoroa
    story.add(Separator())
    story.add(h2("Tokoroa — Nau mai, haere mai"))
    add_sidecar(story, [
        ([h3("A name with a story"),
          p("Tokoroa takes its name from Tokotokoroa o Matarawa, a rangatira of Ngāti Kahupungapunga killed "
            "when Raukawa moved into this land around the 1600s.")],
         img("tokoroa_banner", "Tokoroa town")),
        ([h3("A town of many nations"),
          p("The modern town grew with the forests. As the timber, pulp and paper industries boomed, people came "
            "from more than 25 countries to work here, and stayed.")],
         img("pineman", "The Pine Man carving beside State Highway 1")),
        ([h3("The Talking Poles"),
          p("Walk the Talking Poles trail through the town centre: carvings that tell stories of culture, sport, "
            "industry and the town itself, starting with the Pine Man on State Highway 1.")],
         map_view(webmap, *at(17)[:2], km=1.2, alt="Map of the Talking Poles in central Tokoroa")),
        ([h3("Lake Moananui and Cougar Park"),
          p("Stretch your legs around Lake Moananui, or hit close to 20 forest tracks at Cougar Park.")],
         map_view(webmap, -38.227, 175.868, km=4, alt="Map of Lake Moananui and Cougar Park")),
    ])

    # 9. Follow the river
    story.add(Separator())
    story.add(h2("Follow the river"))
    story.add(p("The Waikato River Trails run more than 100 km beside New Zealand's longest river, through bush, "
                "forest, wetland boardwalks and past the great hydro dams. Ride a section, walk a section, or "
                "link several together."))
    story.add(img("wrt_hero", "Riders on the Waikato River Trails"))
    story.add(builder_step("Add a Map tour block here: Start with a feature service → choose 'SW StoryMap – "
                           "River tour'. Same field settings as the highlights tour. Then delete this note."))
    story.add(h3("Then and now: Pōhaturoa"))
    story.add(Swipe(content=[img("pohaturoa_then", "Pōhaturoa in the timber-milling era"),
                             img("pohaturoa_now", "Pōhaturoa today")]))

    # 10. Suggested itineraries
    story.add(Separator())
    story.add(h2("Suggested itineraries"))
    story.add(Timeline(events=[
        TimelineEvent(contents=[Text("Two hours on the way through", TextStyles.SUBHEADING),
                                p("Coffee and iron art in Tīrau, then the short walk to the Blue Spring from "
                                  "Leslie Road.")]),
        TimelineEvent(contents=[Text("A full day", TextStyles.SUBHEADING),
                                p("Blue Spring in the morning, lunch in Putāruru, the swing bridge and a ride to "
                                  "Jones Landing in the afternoon, sunset at Arapuni.")]),
        TimelineEvent(contents=[Text("A weekend", TextStyles.SUBHEADING),
                                p("Add Tokoroa's Talking Poles and Cougar Park, a soak at Okoroire, and a night "
                                  "at Jim Barnett Reserve or Whakamaru.")]),
    ], style="waterfall"))

    # 11. Plan your visit
    story.add(h2("Plan your visit"))
    story.add(p("Most of South Waikato's highlights are free. Pack layers: the springs are cold year-round and "
                "winter mornings are frosty. Phone coverage is patchy on parts of the river, so download maps "
                "before you go."))
    story.add(Button(link="https://www.waikatorivertrails.co.nz", text="Waikato River Trails"))
    story.add(Button(link="https://www.southwaikato.govt.nz/our-district/attractions", text="More to see and do"))

    # 12. Credits
    credits = story.contents[-1]
    credits.update(heading="Credits and acknowledgements",
                   description="We acknowledge Raukawa and Te Arawa River Iwi, mana whenua of South Waikato. "
                               "PROOF OF CONCEPT: images are placeholders and must be replaced or licensed "
                               "before publishing.")
    credits.add(content="<strong>Images</strong>",
                attribution="Wikimedia Commons contributors, South Waikato District Council, "
                            "Waikato River Trails, Albom Adventures")
    credits.add(content="<strong>Map data</strong>", attribution="Esri, LINZ, South Waikato District Council")

    _apply_pending()
    return story
