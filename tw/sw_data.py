"""Single source of truth for the South Waikato tourism StoryMap PoC.

Everything the notebook needs (points, tour stops, chapter wording, image links)
lives here, so the CSVs and the notebook are generated from the same data.
Coordinates are WGS84 (lat/long). Confidence: high / medium / low (low = place by hand).
"""

CHECKED = "2026-11-04"

COUNCIL = "https://www.southwaikato.govt.nz/repository/libraries/id:24rtvarkd17q9s3wxfnn/hierarchy/our-district"
WRT = "https://www.waikatorivertrails.co.nz/wp-content/uploads"


def commons(filename, width=1600):
    """Direct image link for a Wikimedia Commons file (redirects to the image itself)."""
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{filename.replace(' ', '_')}?width={width}"


IMG = {
    "tirau": commons("The dog and sheep buildings, Tirau, Waikato, New Zealand, 3 April 2008.jpg"),
    "pumptrack": f"{COUNCIL}/attractions/TirauPumpTrack.png",
    "walkway": f"{COUNCIL}/te-waihou-walkway.jpg",
    "leslie": "https://www.albomadventures.com/wp-content/uploads/2021/04/Blue-Spring-Putaruru-IMG_1002.jpg",
    "bluespring": commons("Blue Spring in Putaruru.jpg"),
    "bluespring_council": f"{COUNCIL}/attractions/BlueSprings22%20crop.jpg",
    "timber": f"{COUNCIL}/attractions/TimberMuseum.png",
    "arapuni_wrt": f"{WRT}/2022/07/Arapuni.jpg",
    "bridge": commons("Arapuni Swing Bridge.jpg"),
    "bridge_council": f"{COUNCIL}/attractions/AraBridge.png",
    "powerstation": commons("Arapuni power station.JPG"),
    "dam": commons("Arapuni dam one lane bridge.jpg"),
    "karapiro": f"{WRT}/2022/07/Karapiro.jpg",
    "jimbarnett": f"{COUNCIL}/attractions/JimBarnett.png",
    "waipapa": f"{WRT}/2022/07/Waipapa.jpg",
    "maraetai": f"{WRT}/2022/07/Maraetai.jpg",
    "whakamaru": f"{WRT}/2022/07/trail-whakamaru.jpg",
    "atiamuri": f"{WRT}/2026/10/atiamuripreview.jpg",
    "wrt_hero": f"{WRT}/2022/07/HERO-IMAGE-LAYER.jpg",
    "pineman": commons("Pine Man Tokoroa.jpg"),
    "talkingpole": commons("Tokoroa Talking Pole.jpg"),
    "tokoroa_banner": f"{COUNCIL}/about-district/publishingimages/Banner_Tokoroa.png",
    "moananui": f"{COUNCIL}/attractions/LakeMoananui.png",
    "cougar": f"{COUNCIL}/attractions/CougarPark.png",
    "ongaroto": f"{COUNCIL}/attractions/Ongaroto.png",
    "hatupatu": f"{COUNCIL}/attractions/Hatupatu.png",
    "pohaturoa_now": commons("Mount Pohaturoa, Atiamuri.jpg"),
    "pohaturoa_then": commons(
        "Pohaturoa Rock, near Atiamuri, in timber milling area owned by the Taupo Totara Timber Company ATLIB 337337.png"
    ),
}

CREDIT = {
    "commons": "Wikimedia Commons (see file page for licence)",
    "council": "South Waikato District Council",
    "wrt": "Waikato River Trails",
    "blog": "Albom Adventures (PoC only)",
}

# fmt: off
# id, name, name_mi, town, chapter, category, lat, long, confidence, short_text, image key, credit key, link
POINTS = [
    (1,  "Tīrau sheep and dog (i-SITE)", "", "Tīrau", "5", "Icon", -37.9769, 175.7563, "high",
     "Giant corrugated-iron sheep and dog on Main Road. The dog houses the visitor centre; the whole street is a gallery of iron art.",
     "tirau", "commons", "https://teara.govt.nz/en/interactive/35240/roadside-stories-tirau-corrugated-iron-capital"),
    (2,  "Tīrau Domain pump track", "", "Tīrau", "5", "Family", -37.9859, 175.7673, "medium",
     "A great ride for kids just off the SH1 roundabout, with parking and room for a picnic.",
     "pumptrack", "council", "https://www.southwaikato.govt.nz/our-district/attractions"),
    (3,  "Okoroire Hot Springs Hotel", "", "Tīrau", "5", "Relax", -37.9534, 175.8037, "high",
     "An 1880s country hotel with bush-fringed hot pools above the Waihou River. Paid entry at reception.",
     "", "", "https://www.okohotel.co.nz/experiences/hot-springs/"),
    (4,  "Putāruru waterpark", "", "Putāruru", "6", "Town", -38.0501, 175.7801, "high",
     "A mosaic waterpark with native planting in the middle of town, beside the food court.",
     "", "", "https://www.newzealand.com/au/putaruru/"),
    (5,  "Te Waihou Walkway – Whites Road car park", "", "Putāruru", "6", "Access", -38.0195, 175.8133, "medium",
     "Start here for the full 4.7 km walk (about 1.5 hours each way). Swimming is allowed at this end.",
     "walkway", "council", "https://southwaikato.govt.nz/our-district/sport-and-recreation/parks-and-reserves/te-waihou-walkway"),
    (6,  "Te Waihou Walkway – Leslie Road car park", "", "Putāruru", "6", "Access", -38.0358, 175.8421, "high",
     "The short way in: the Blue Spring is about 800 m from this car park.",
     "leslie", "blog", "https://southwaikato.govt.nz/our-district/sport-and-recreation/parks-and-reserves/te-waihou-walkway"),
    (7,  "Blue Spring", "Te Puna", "Putāruru", "6", "Icon", -38.0361, 175.8357, "high",
     "Water that fell as rain 50 to 100 years ago surfaces here, so clear it glows blue. Look, don't swim.",
     "bluespring", "commons", "https://southwaikato.govt.nz/our-district/sport-and-recreation/parks-and-reserves/te-waihou-walkway"),
    (8,  "New Zealand Timber Museum", "", "Putāruru", "6", "Heritage", -38.0700, 175.7904, "high",
     "The story of New Zealand's timber industry, just south of Putāruru on SH1.",
     "timber", "council", "https://www.nztm.org.nz/"),
    (9,  "Arapuni village", "", "Arapuni", "7", "Town", -38.0687, 175.6502, "medium",
     "A village built for the power scheme. Brunch, the bridge and the river trail are all a short walk apart.",
     "arapuni_wrt", "wrt", "https://www.southwaikato.govt.nz/our-district/about-district/arapuni"),
    (10, "Arapuni Suspension Bridge", "", "Arapuni", "7", "Icon", -38.0706, 175.6448, "high",
     "Built in 1925 for power station workers: 152 m long, 54 m above the gorge, and still swaying.",
     "bridge", "commons", "https://www.heritage.org.nz/list-details/4168/Listing"),
    (11, "Arapuni Power Station", "", "Arapuni", "7", "Heritage", -38.0709, 175.6439, "high",
     "The 'Old Workhorse of the Waikato', first generating in 1929. Best seen from the bridge.",
     "powerstation", "commons", "https://www.engineeringnz.org/programmes/heritage/heritage-records/arapuni-power-station-and-dam/"),
    (12, "Arapuni Dam", "", "Arapuni", "7", "Heritage", -38.0824, 175.6392, "high",
     "The first government-built high dam on the Waikato. The road across it is closed for repairs from September 2026.",
     "dam", "commons", "https://www.waikatorivertrails.co.nz"),
    (13, "Jones Landing", "", "Arapuni", "7", "River", -38.1029, 175.6355, "medium",
     "Boat ramp, picnic and swim spot under fissured ignimbrite cliffs on Lake Arapuni.",
     "", "", "https://www.southwaikato.govt.nz/our-district/sport-and-recreation/parks-and-reserves/jones-landing"),
    (14, "Pokaiwhenua Bridge trailhead", "", "Arapuni", "9", "River", -37.9834, 175.6601, "high",
     "Northern start of the Waikato River Trails' Karapiro section (11.5 km, grade 3).",
     "karapiro", "wrt", "https://www.waikatorivertrails.co.nz/trail/karapiro/"),
    (15, "Jim Barnett Reserve", "", "Waotu", "9", "Nature", -38.1553, 175.6952, "medium",
     "Thirteen easy tracks beside the Waikato: glow worms, an old tramway, ancient tōtara and a campsite.",
     "jimbarnett", "council", "https://www.southwaikato.govt.nz/our-district/sport-and-recreation/parks-and-reserves/jim-barnett-reserve"),
    (16, "Waipapa Dam", "", "Waotu", "9", "River", -38.2919, 175.6836, "high",
     "Hinge point between the Arapuni and Waipapa trail sections. Check closures before riding.",
     "waipapa", "wrt", "https://www.waikatorivertrails.co.nz/trail/waipapa/"),
    (17, "Tokoroa Pine Man", "", "Tokoroa", "8", "Icon", -38.2187, 175.8735, "high",
     "The best-known Talking Pole, on SH1, honouring the generations who worked the forests.",
     "pineman", "commons", "https://southwaikato.govt.nz/our-district/arts-and-culture/talking-poles/details/the-pine-man"),
    (18, "Talking Pole Forest, Leith Place", "", "Tokoroa", "8", "Art", -38.2185, 175.8731, "medium",
     "Carvings that tell stories of culture, sport, industry and the town. Start of the Talking Poles trail.",
     "talkingpole", "commons", "https://www.southwaikato.govt.nz/our-district/arts-and-culture/talking-poles"),
    (19, "Te Whare o Raukawa", "", "Tokoroa", "2", "Culture", -38.2195, 175.8715, "low",
     "Raukawa iwi headquarters in the Tokoroa CBD. PLACE BY HAND before publishing.",
     "", "", "https://raukawa.org.nz/"),
    (20, "Lake Moananui", "", "Tokoroa", "8", "Nature", -38.2332, 175.8523, "high",
     "A 27-hectare park around a lake on the Matarawa Stream, with a lakeside walkway and footbridges.",
     "moananui", "council", "https://www.southwaikato.govt.nz/our-district/attractions"),
    (21, "Cougar Park", "", "Tokoroa", "8", "Adventure", -38.2207, 175.8831, "high",
     "Close to 20 forest mountain-bike tracks off Mossop Road, for most abilities.",
     "cougar", "council", "https://www.southwaikato.govt.nz/our-district/attractions"),
    (22, "Colson's Hill lookout", "", "Tokoroa", "8", "Lookout", -38.2250, 175.8900, "low",
     "Lookout over Tokoroa at the top of Lion Drive. PLACE BY HAND before publishing.",
     "", "", "https://www.southwaikato.govt.nz/our-district/about-district/tokoroa"),
    (23, "Lake Whakamaru Reserve", "", "Whakamaru", "9", "River", -38.4275, 175.8207, "medium",
     "Council reserve on a shallow, summer-warm hydro lake. Picnic, swim and trail access.",
     "whakamaru", "wrt", "https://www.waikatorivertrails.co.nz/trail/whakamaru/"),
    (24, "Ongaroto Bluffs staircase", "", "Whakamaru", "9", "Lookout", -38.4250, 175.8600, "low",
     "Bush stairs to a summit view over the Waikato valley to Pōhaturoa. PLACE BY HAND before publishing.",
     "ongaroto", "council", "https://www.southwaikato.govt.nz/our-district/attractions"),
    (25, "Hatupatu's Rock", "Te Kōhatu-o-Hatupatu", "Ātiamuri", "4", "Culture", -38.3788, 176.0021, "high",
     "A wāhi tapu beside SH1, where Hatupatu hid from the bird-woman Kurangaituku. View from the roadside.",
     "hatupatu", "council", "https://www.southwaikato.govt.nz/our-district/attractions"),
    (26, "Pōhaturoa", "", "Ātiamuri", "4", "Culture", -38.4017, 176.0088, "medium",
     "A volcanic rock and ancient pā site rising 240 m over the river, prominent in Raukawa and Arawa history.",
     "pohaturoa_now", "commons", "https://www.southwaikato.govt.nz/our-district/attractions"),
    (27, "Lake Maraetai (Mangakino lakefront)", "", "Mangakino", "9", "River", -38.3705, 175.7740, "low",
     "Bush trail and suspension bridges between Waipapa and Mangakino. Just over the district boundary. PLACE BY HAND.",
     "maraetai", "wrt", "https://www.waikatorivertrails.co.nz/trail/maraetai/"),
]
# fmt: on

POINT_FIELDS = ["id", "name", "name_mi", "town", "chapter", "category", "lat", "long",
                "confidence", "short_text", "image_url", "image_credit", "alt_text", "link", "last_checked"]

# Guided tours: (tour order, point id, optional caption override)
HIGHLIGHTS_TOUR = [(1, 1), (2, 3), (3, 7), (4, 8), (5, 10), (6, 15), (7, 17), (8, 20), (9, 21), (10, 26)]
RIVER_TOUR = [(1, 14), (2, 10), (3, 13), (4, 15), (5, 16), (6, 27), (7, 23), (8, 24)]


def point_rows():
    rows = []
    for (pid, name, name_mi, town, chapter, cat, lat, lon, conf, text, img, credit, link) in POINTS:
        rows.append({
            "id": pid, "name": name, "name_mi": name_mi, "town": town, "chapter": chapter,
            "category": cat, "lat": lat, "long": lon, "confidence": conf, "short_text": text,
            "image_url": IMG.get(img, "") if img else "",
            "image_credit": CREDIT.get(credit, "") if credit else "",
            "alt_text": f"Photo of {name}" if img else "",
            "link": link, "last_checked": CHECKED,
        })
    return rows


# Rough box around South Waikato (plus Mangakino, just over the boundary). Points outside it are flagged.
DISTRICT_BBOX = {"lat_min": -38.50, "lat_max": -37.90, "lon_min": 175.55, "lon_max": 176.10}


def check_data():
    """Return (errors, warnings). Errors would break the build or the tours; warnings need a look."""
    errors, warnings = [], []
    ids = [p[0] for p in POINTS]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        errors.append(f"Duplicate point ids: {dupes}")
    known = set(ids)
    for p in POINTS:
        pid, name, *_ = p
        lat, lon, conf, img, credit = p[6], p[7], p[8], p[10], p[11]
        if len(p) != 13:
            errors.append(f"Point {pid} has {len(p)} values, expected 13")
        if img and img not in IMG:
            errors.append(f"Point {pid} ({name}): image key '{img}' is not in IMG")
        if credit and credit not in CREDIT:
            errors.append(f"Point {pid} ({name}): credit key '{credit}' is not in CREDIT")
        if img and not credit:
            warnings.append(f"Point {pid} ({name}): has an image but no credit")
        b = DISTRICT_BBOX
        if not (b["lat_min"] <= lat <= b["lat_max"] and b["lon_min"] <= lon <= b["lon_max"]):
            warnings.append(f"Point {pid} ({name}): {lat}, {lon} is outside the district box")
        if conf not in ("high", "medium", "low"):
            errors.append(f"Point {pid} ({name}): confidence '{conf}' should be high, medium or low")
        elif conf == "low":
            warnings.append(f"Point {pid} ({name}): low confidence, move it in Map Viewer")
    for tour_name, tour in (("Highlights", HIGHLIGHTS_TOUR), ("River", RIVER_TOUR)):
        orders = sorted(t[0] for t in tour)
        if orders != list(range(1, len(tour) + 1)):
            errors.append(f"{tour_name} tour: tour_order should run 1..{len(tour)}, got {orders}")
        for order, pid, *_ in tour:
            if pid not in known:
                errors.append(f"{tour_name} tour stop {order}: point id {pid} doesn't exist")
            elif not PT_IMG.get(pid):
                warnings.append(f"{tour_name} tour stop {order} ({PT_NAME[pid]}): no image, "
                                "so the tour slide will be blank")
    return errors, warnings


PT_IMG = {p[0]: p[10] for p in POINTS}
PT_NAME = {p[0]: p[1] for p in POINTS}


def tour_rows(tour):
    by_id = {r["id"]: r for r in point_rows()}
    out = []
    for order, pid, *_ in tour:
        r = dict(by_id[pid])
        r["tour_order"] = order
        # Tour descriptions render <a> links, so add a "more" link for readers
        r["description"] = f'{r["short_text"]} <a href="{r["link"]}">More</a>'
        out.append(r)
    return out
