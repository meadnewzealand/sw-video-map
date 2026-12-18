"""Te Waihou Walkway / Blue Spring StoryMap (PoC). build_tw(gis) makes the tour map and the story draft."""
import json, math, os, uuid, random, string, urllib.request
from arcgis.apps.storymap import StoryMap, Image, Embed, Button, Sidecar, Themes
from arcgis.apps.storymap.story_content import Navigation, SidecarSlide
import sw_story as s
from sw_story import h2, h3, p

FOLDER = "SW Tourism StoryMap PoC"
TITLE = "Te Waihou Walkway and the Blue Spring (PoC)"
MAP_TITLE = "Te Waihou StoryMap - tour map"
TAGS = ["South Waikato", "tourism", "StoryMap", "PoC", "Te Waihou", "Blue Spring"]
GH = "https://meadnewzealand.github.io/sw-video-map/"
VIDEO_MAP = GH + "tewaihou.html"
COUNCIL = "https://www.southwaikato.govt.nz/our-district/sport-and-recreation/parks-and-reserves/te-waihou-walkway-blue-spring"
LESLIE = (-38.03552, 175.84171)          # 372 Leslie Road, Tapapa: Blue Spring car park
DIRECTIONS = f"https://www.google.com/maps/dir/?api=1&destination={LESLIE[0]},{LESLIE[1]}"
AGOL = "https://www.arcgis.com/sharing/rest/content/items/{}/data"
PHOTOS = {"cover": GH + "tw/blue-spring-news.jpg", "aerial": GH + "tw/bluesprings22.jpg",
          "weed": GH + "tw/te-waihou-blue-spring.jpg",
          "walkway": AGOL.format("cbb827979b4f4da58cf8b2587c824138"),
          "spring2": AGOL.format("ae10a8b93d1e4919aa77858a97670629")}
SR = {"wkid": 102100, "latestWkid": 3857}
BLUE = {"themeColor1": "#0B4F7C", "themeColor2": "#1FB5C9", "themeColor3": "#0B2A4A",
        "headerFooterBackgroundColor": "#0B2A4A", "backgroundColor": "#F2FAFC",
        "titleColor": "#0B2A4A", "bodyColor": "#1D2B36", "buttonColor": "#0B4F7C"}

# name, text, photo, alt, lat, lon, heading
STOPS = [
    ("Whites Road (SH28)",
     "The downstream end, on SH28 near Putāruru. A NZTA rest area with toilets, and the best place for a swim. "
     "From here it's about 1.5 hours one way to the spring. Parking is limited and right on the highway.",
     "walkway", "The walkway beside the Waihou River", -38.01898, 175.81388, 177),
    ("River flats and farmland",
     "The track follows the Waihou upstream through farmland. It crosses private land: stay on the track and "
     "leave gates as you find them.",
     "weed", "Clear water and green weed in the Waihou River", -38.02603, 175.81679, 141),
    ("The halfway loop",
     "About halfway the track splits for around 500 m, with a bridge over the river at each end. "
     "There are toilets along this stretch.",
     "aerial", "Aerial view of the boardwalk beside the river", -38.03306, 175.82595, 138),
    ("The Blue Spring",
     "Te Puna, the Blue Spring: 700 litres a second of 11°C water. Please don't swim here: it damages the "
     "riverbank plants that shelter fish. The viewing deck has toilets nearby.",
     "cover", "The Blue Spring, clear blue water among ferns", -38.03612, 175.83566, 111),
    ("Leslie Road car park",
     "The easy way in: about 15 minutes' walk to the spring. Park here, at the end of Leslie Road, "
     "3.6 km off SH28 on an unsealed road.",
     "spring2", "The Blue Spring", LESLIE[0], LESLIE[1], 250),
]

_TMP = os.path.join(os.getcwd(), "tw_img")


def _photo(key, alt):
    """Download a photo once and add it as a story resource (local file)."""
    url = PHOTOS[key]
    os.makedirs(_TMP, exist_ok=True)
    f = os.path.join(_TMP, key + ".jpg")
    if not os.path.exists(f):
        urllib.request.urlretrieve(url, f)
    im = Image(f)
    s._PENDING.append(("image", im, alt, None))
    return im


def _xy(lat, lon):
    r = 6378137.0
    return math.radians(lon) * r, math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * r


def _camera(lat, lon, heading, ground=200, height=380, tilt=62):
    back = height * math.tan(math.radians(tilt))
    h = math.radians(heading)
    cx, cy = _xy(lat - back * math.cos(h) / 111320, lon - back * math.sin(h) / (111320 * math.cos(math.radians(lat))))
    tx, ty = _xy(lat, lon)
    cam = {"position": {"spatialReference": SR, "x": cx, "y": cy, "z": ground + height}, "heading": heading, "tilt": tilt}
    return cam, {"spatialReference": SR, "x": tx, "y": ty, "z": ground}, math.hypot(back, height)


def tour_map_json(route):
    path = [list(_xy(lat, lon)) for lon, lat in route]
    def fc(lid, title, color, width):
        return {"id": lid, "title": title, "visibility": True, "opacity": 1, "featureCollection": {"layers": [{
            "layerDefinition": {"name": title, "type": "Feature Layer", "geometryType": "esriGeometryPolyline",
                                "objectIdField": "OBJECTID",
                                "fields": [{"name": "OBJECTID", "type": "esriFieldTypeOID", "alias": "OBJECTID"},
                                           {"name": "name", "type": "esriFieldTypeString", "alias": "Name", "length": 80}],
                                "drawingInfo": {"renderer": {"type": "simple", "symbol": {
                                    "type": "esriSLS", "style": "esriSLSSolid", "color": color, "width": width}}}},
            "featureSet": {"geometryType": "esriGeometryPolyline", "features": [{
                "geometry": {"paths": [path], "spatialReference": SR},
                "attributes": {"OBJECTID": 1, "name": "Te Waihou Walkway"}}]}}]}}
    xs, ys = [q[0] for q in path], [q[1] for q in path]
    pad = 400
    return {
        "operationalLayers": [fc("walk_halo", "Walkway outline", [255, 255, 255, 230], 6),
                              fc("walk", "Te Waihou Walkway", [31, 181, 201, 255], 3.5)],
        "baseMap": {"title": "Imagery Hybrid", "baseMapLayers": [
            {"id": "imagery", "title": "World Imagery", "layerType": "ArcGISTiledMapServiceLayer",
             "itemId": "10df2279f9684e4a9f6a7f08febac2a9", "visibility": True, "opacity": 1,
             "url": "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer"},
            {"id": "hybrid", "title": "Hybrid Reference Layer", "layerType": "VectorTileLayer", "isReference": True,
             "itemId": "30d6b8271e1849cd9c3042060001f425", "visibility": True, "opacity": 1,
             "styleUrl": "https://cdn.arcgis.com/sharing/rest/content/items/30d6b8271e1849cd9c3042060001f425/resources/styles/root.json"}]},
        "spatialReference": SR,
        "initialState": {"viewpoint": {"targetGeometry": {"spatialReference": SR, "xmin": min(xs) - pad,
                                                          "ymin": min(ys) - pad, "xmax": max(xs) + pad, "ymax": max(ys) + pad}}},
        "version": "2.31", "authoringApp": "sw_storymap_builder", "authoringAppVersion": "4"}


def make_tour_map(gis, route):
    me = gis.users.me.username
    data = json.dumps(tour_map_json(route))
    hits = [h for h in gis.content.search(f'title:"{MAP_TITLE}" AND owner:{me}', item_type="Web Map", max_items=10)
            if h.title == MAP_TITLE]
    if hits:
        hits[0].update(data=data)
        return hits[0]
    fld = gis.content.folders.get(FOLDER)
    return fld.add({"title": MAP_TITLE, "type": "Web Map", "tags": TAGS, "text": data,
                    "snippet": "Map for the 3D tour in the Te Waihou Walkway StoryMap PoC"}).result()


def _uid(prefix):
    return prefix + "".join(random.choices(string.ascii_letters + string.digits, k=6))


def add_tour(story, tour_map, after):
    props = story._properties
    root = props["nodes"][props["root"]]
    places, geoms = [], {}
    for name, text, key, alt, lat, lon, heading in STOPS:
        t, c, im = h3(name), p(text), _photo(key, alt)
        for blk in (t, c, im):
            story.add(blk)
            root["children"].remove(blk._node)
        fid = str(uuid.uuid4())
        cam, target, dist = _camera(lat, lon, heading)
        geoms[fid] = {"id": fid, "type": "POINT_NUMBERED_TOUR", "nodes": [{"long": lon, "lat": lat}],
                      "scale": round(dist * 3.0),
                      "viewpoint": {"rotation": (360 - heading) % 360, "scale": round(dist * 3.8),
                                    "targetGeometry": target, "camera": cam}}
        slider = _uid("n-")
        props["nodes"][slider] = {"type": "carousel", "children": [im._node]}
        places.append({"id": _uid("n-"), "featureId": fid, "title": t._node, "contents": [c._node], "media": slider})
    res_id, map_id, tour_id = _uid("r-"), _uid("n-"), _uid("n-")
    props["resources"][res_id] = {"type": "webmap", "data": {"type": "minimal", "itemType": "Web Map",
                                                             "itemId": tour_map.id}}
    props["nodes"][map_id] = {"type": "tour-map", "data": {"geometries": geoms, "mode": "3d", "locate": False,
                                                           "basemap": {"type": "resource", "value": res_id}}}
    props["nodes"][tour_id] = {"type": "tour", "data": {
        "type": "guided-tour", "subtype": "map-focused", "narrativePanelPosition": "start",
        "narrativePanelSize": "small", "accentColor": "themeColor2", "map": map_id, "places": places}}
    kids = root["children"]
    kids.insert(kids.index(after._node) + 1, tour_id)


def _blue_theme(story):
    story.theme(Themes.SUMMIT)
    for r in story._properties["resources"].values():
        if r.get("type") == "story-theme":
            r.setdefault("data", {})["themeBaseVariableOverrides"] = dict(BLUE)


def build(story, tour_map):
    s._PENDING.clear()
    _blue_theme(story)

    cover = story.contents[0]
    cover.type = "full"
    cover.title = "Te Waihou"
    cover.summary = "A 4.7 km riverside walk to the Blue Spring, one of the clearest springs you'll ever see."
    cover.media = _photo("cover", "The Blue Spring, clear blue water among tree ferns")

    walk = h2("The walk")
    story.add(walk)
    story.add(p("Te Waihou Walkway follows the Waihou River through farmland and native bush to the Blue Spring, "
                "near Putāruru. It's 4.7 km one way: about 1.5 hours from Whites Road, or 15 minutes from "
                "Leslie Road. Mostly easy, with a few short steep sections."))
    intro = p("Follow it upstream, stop by stop. Tap a number on the map.")
    story.add(intro)

    video = h2("Walk it with us")
    story.add(video)
    story.add(p("Press play and the dot follows the walker along the river. Click the line or a chapter to jump ahead."))
    em = Embed(VIDEO_MAP)
    story.add(em)
    node = story._properties["nodes"][em._node]
    node["data"].update(display="inline", title="Te Waihou Walkway video map",
                        alt="Map of the walkway with a video of the walk; a dot shows where the walker is")
    node.setdefault("config", {})["size"] = "full"

    water = h2("Where the water comes from")
    story.add(water)
    sc = Sidecar(style="floating-panel")
    story.add(sc)
    sc.slides = [
        SidecarSlide(content=[h3("Rain from the Mamaku"),
                              p("The water falls as rain on the Kaimai Ranges and Mamaku Plateau, then takes 50 to "
                                "100 years to travel underground to the spring.")],
                     media=_photo("aerial", "The boardwalk and river from above")),
        SidecarSlide(content=[h3("Why it's so blue"),
                              p("Underground aquifers filter out the particles, so the water comes up clear "
                                "blue-green. It flows at 700 litres a second and stays at 11°C all year.")],
                     media=_photo("weed", "Clear water and green weed in the Waihou River")),
        SidecarSlide(content=[h3("Water for Putāruru"),
                              p("The spring supplies about half of Putāruru and three water bottlers. Bottlers don't "
                                "draw from the Blue Spring itself; council supplies them under agreement. It's "
                                "UV treated in the shed by the spring and tested every few days.")],
                     media=_photo("spring2", "The Blue Spring")),
    ]

    story_h = h2("A river with a long story")
    story.add(story_h)
    story.add(p("The Waihou rises near Ngātira Marae, on the boundaries of Raukawa. Kīngi Tāwhiao, the second Māori "
                "King, used the river as his main route, for food and for flax. The Tainui tūpuna Kahupeka crossed "
                "the Upper Waihou on her journeys between Pirongia, Te Aroha and Whakamaru."))
    story.add(p("The Edmeades family began farming the fern and tī tree country here in 1938. Helen Clark opened the "
                "walkway on 15 April 2000, and it fully reopened on 27 June 2025 after a $2.1 million track upgrade."))

    there = h2("Getting there")
    story.add(there)
    story.add(p("<strong>Park at Leslie Road.</strong> It's the closest car park to the Blue Spring (about 15 minutes' "
                "walk), it was tripled in size in the 2025 upgrade, and it keeps cars off the state highway. "
                "From Putāruru, take SH28 towards Tauranga. Turn onto Leslie Road next to the Whites Road rest area "
                "and drive 3.6 km to the car park at the end (372 Leslie Road). The last stretch is unsealed."))
    story.add(p("Walking the whole track? Start at Whites Road (SH28), but parking there is limited and right on a "
                "busy highway. Leave a car at each end, or walk back the same way (about 3 hours return). "
                "There's no bus from Putāruru, and weekends and holidays get busy: go early on a weekday."))
    story.add(Button(link=DIRECTIONS, text="Directions to Leslie Road car park"))

    care = h2("Look after the taonga")
    story.add(care)
    story.add(p("Stay on the marked track, leave gates as you find them and take your rubbish home: the walk crosses "
                "private farmland. No dogs, no camping, no bikes and no drones. Swim at the Whites Road end, not at "
                "the Blue Spring. Fishing is fine with a licence (sold at council offices and the Putāruru "
                "Information Centre)."))
    story.add(p("Toilets are at Whites Road, along the track and near the Blue Spring viewing deck. The path from "
                "Leslie Road to the deck suits a mobility scooter, but isn't ideal for a standard wheelchair."))
    story.add(Button(link=COUNCIL, text="Council walkway page"))

    nav = next((c for c in story.contents if isinstance(c, Navigation)), None)
    if nav is not None:
        nav.links = [walk, video, water, story_h, there, care]
        nav.hidden = False

    credits = story.contents[-1]
    credits.update(heading="Credits",
                   description="We acknowledge Raukawa, mana whenua of the Upper Waihou. PROOF OF CONCEPT.")
    credits.add(content="<strong>Photos</strong>", attribution="South Waikato District Council")
    credits.add(content="<strong>Walk video</strong>", attribution="Quiet Trails 4k (YouTube) - permission to be confirmed")
    credits.add(content="<strong>Map</strong>",
                attribution="Esri World Imagery; walkway traced from LINZ river centrelines (approximate)")

    add_tour(story, tour_map, after=intro)
    s._apply_pending()
    return story


def build_tw(gis):
    for f in ("sw_data.py", "sw_story.py"):
        if not os.path.exists(f):
            open(f, "wb").write(urllib.request.urlopen(GH + "tw/" + f).read())
    route = json.loads(urllib.request.urlopen(GH + "tw/route.json").read())
    tour_map = make_tour_map(gis, route)
    print("Tour map:", tour_map.id)
    me = gis.users.me.username
    for old in gis.content.search(f'title:"{TITLE}" AND owner:{me}', item_type="StoryMap", max_items=20):
        if old.title == TITLE and "smstatuspublished" not in old.typeKeywords:
            old.delete()
            print("Deleted old draft", old.id)
    story = StoryMap(gis=gis)
    try:
        build(story, tour_map)
        item = story.save(title=TITLE, tags=TAGS, publish=False)
    except Exception:
        story._item.delete()
        print("Build failed; half-built story deleted.")
        raise
    item.move(FOLDER)
    print("Story:", f"https://storymaps.arcgis.com/stories/{item.id}/edit")
    return item


ROUTE_TITLE = "Te Waihou Walkway - route (approx)"


def add_route_layer(gis):
    """Publish the walkway line as a hosted layer (3D tours don't draw inline layers) and put it on the tour map."""
    import tempfile
    me = gis.users.me.username
    fls = [h for h in gis.content.search(f'title:"{ROUTE_TITLE}" AND owner:{me}', item_type="Feature Layer", max_items=5)
           if h.title == ROUTE_TITLE]
    if fls:
        fl = fls[0]
    else:
        route = json.loads(urllib.request.urlopen(GH + "tw/route.json").read())
        gj = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "Te Waihou Walkway"},
                                                         "geometry": {"type": "LineString", "coordinates": route}}]}
        path = os.path.join(tempfile.mkdtemp(), "te_waihou_route.geojson")
        json.dump(gj, open(path, "w"))
        src = gis.content.folders.get(FOLDER).add({"title": ROUTE_TITLE, "type": "GeoJson", "tags": TAGS,
                                                   "snippet": "Approximate walkway line traced from LINZ river centrelines"},
                                                  file=path).result()
        fl = src.publish()
        fl.move(FOLDER)
    url = fl.layers[0].url
    m = [h for h in gis.content.search(f'title:"{MAP_TITLE}" AND owner:{me}', item_type="Web Map", max_items=5)
         if h.title == MAP_TITLE][0]
    data = m.get_data()
    sym = lambda c, w: {"type": "simple", "symbol": {"type": "esriSLS", "style": "esriSLSSolid", "color": c, "width": w}}
    data["operationalLayers"] = [
        {"id": "walk_halo", "title": "Walkway outline", "url": url, "itemId": fl.id, "layerType": "ArcGISFeatureLayer",
         "visibility": True, "opacity": 1, "layerDefinition": {"drawingInfo": {"renderer": sym([255, 255, 255, 230], 6)}}},
        {"id": "walk", "title": "Te Waihou Walkway", "url": url, "itemId": fl.id, "layerType": "ArcGISFeatureLayer",
         "visibility": True, "opacity": 1, "layerDefinition": {"drawingInfo": {"renderer": sym([31, 181, 201, 255], 3.5)}},
         "popupInfo": {"title": "{name}", "description": "4.7 km, Whites Road (SH28) to Leslie Road. Line is approximate."}}]
    m.update(data=json.dumps(data))
    print("Route layer:", fl.id, "on tour map", m.id)
    return fl
