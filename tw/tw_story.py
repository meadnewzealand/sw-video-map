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


def build(story, tour_map, catch_map=None):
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
                              p("Rain soaks into the Mamaku Plateau, at the southern end of the Kaimai Ranges, and "
                                "seeps down into the rock. Underground it flows about 22 km west beneath the plateau "
                                "and rises again at the Blue Spring. The shaded area is the land that feeds it. "
                                "The journey takes 50 to 100 years, about 56 on average."),
                              p("<em>The underground path is illustrative.</em>")],
                     media=(scene_view(catch_map) if getattr(catch_map, 'type', '') == 'Web Scene' else catch_view(catch_map)) if catch_map else _photo("aerial", "The boardwalk and river from above")),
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
    credits.add(content="<strong>Spring catchment</strong>",
                attribution="Approximate, after GNS Science for Waikato Regional Council, TR 2012/16 (Figure 4.5)")

    add_tour(story, tour_map, after=intro)
    s._apply_pending()
    _apply_scene_views(story)
    return story


def build_tw(gis):
    for f in ("sw_data.py", "sw_story.py"):
        if not os.path.exists(f):
            open(f, "wb").write(urllib.request.urlopen(GH + "tw/" + f).read())
    route = json.loads(urllib.request.urlopen(GH + "tw/route.json").read())
    tour_map = make_tour_map(gis, route)
    print("Tour map:", tour_map.id)
    add_route_layer(gis)                 # hosted walkway line back on the tour map
    make_catch_map(gis, route)
    make_catch_layers(gis)               # hosted zone / flow / place layers
    catch_map = make_catch_scene(gis)    # 3D scene for the "Rain from the Mamaku" card
    me = gis.users.me.username
    for old in gis.content.search(f'title:"{TITLE}" AND owner:{me}', item_type="StoryMap", max_items=20):
        if old.title == TITLE and "smstatuspublished" not in old.typeKeywords:
            old.delete()
            print("Deleted old draft", old.id)
    story = StoryMap(gis=gis)
    try:
        build(story, tour_map, catch_map)
        item = story.save(title=TITLE, tags=TAGS, publish=False)
    except Exception:
        story._item.delete()
        print("Build failed; half-built story deleted.")
        raise
    item.move(FOLDER)
    print("Story:", f"https://storymaps.arcgis.com/stories/{item.id}/edit")
    return item


# ---------- where the water comes from ----------------------------------------------
CATCH_TITLE = "Te Waihou StoryMap - where the water comes from"
# Combined total time-of-travel capture zone, traced by eye from GNS Science / Waikato Regional
# Council TR 2012/16, Figure 4.5 (82 km2 as traced; the report gives 64-92 km2). Approximate.
CATCHMENT = [[175.82438, -38.03759], [175.82513, -38.03222], [175.82891, -38.02894], [175.83381, -38.02745], [175.84023, -38.02715], [175.84702, -38.02835], [175.85382, -38.03163], [175.86401, -38.03699], [175.87533, -38.04266], [175.88854, -38.04833], [175.90175, -38.0534], [175.91685, -38.05787], [175.93006, -38.06175], [175.94893, -38.06652], [175.9678, -38.07099], [175.98667, -38.07457], [176.00554, -38.07785], [176.02441, -38.07994], [176.04328, -38.08172], [176.06215, -38.08262], [176.08102, -38.08292], [176.08102, -38.1196], [176.06215, -38.1184], [176.04328, -38.11602], [176.02441, -38.11333], [176.00554, -38.11065], [175.98289, -38.10647], [175.96025, -38.10141], [175.9376, -38.09574], [175.91118, -38.08828], [175.89231, -38.08172], [175.87344, -38.07516], [175.85835, -38.0695], [175.84702, -38.06443], [175.83759, -38.05906], [175.83004, -38.0531], [175.82513, -38.04713], [175.82287, -38.04206], [175.82438, -38.03759]]
FLOW = [[176.07725, -38.1017], [176.04328, -38.09872], [176.00554, -38.09365], [175.9678, -38.0859], [175.93006, -38.07636], [175.89986, -38.06592], [175.87344, -38.05399], [175.8508, -38.04355], [175.83872, -38.03759]]
DIVIDE = (-38.1012, 176.0770)   # east end of the zone: groundwater divide near Mamaku


def _fc(lid, title, gtype, feats, symbol, label=None, placement=None):
    fields = [{"name": "OBJECTID", "type": "esriFieldTypeOID", "alias": "OBJECTID"},
              {"name": "name", "type": "esriFieldTypeString", "alias": "Name", "length": 80}]
    ld = {"name": title, "type": "Feature Layer", "geometryType": gtype, "objectIdField": "OBJECTID",
          "fields": fields, "drawingInfo": {"renderer": {"type": "simple", "symbol": symbol}}}
    if label:
        ld["drawingInfo"]["labelingInfo"] = [{"labelExpressionInfo": {"expression": "$feature.name"},
                                              "labelPlacement": placement, "symbol": {
            "type": "esriTS", "color": [255, 255, 255, 255], "haloColor": [11, 42, 74, 255], "haloSize": 1.5,
            "font": {"family": "Arial", "size": 12, "weight": "bold"}}}]
    fs = [{"geometry": dict(g, spatialReference=SR), "attributes": {"OBJECTID": i + 1, "name": n}}
          for i, (g, n) in enumerate(feats)]
    lyr = {"id": lid, "title": title, "layerType": "ArcGISFeatureLayer", "visibility": True, "opacity": 1,
           "featureCollection": {"showLegend": False, "layers": [{"layerDefinition": ld, "featureSet": {
               "geometryType": gtype, "features": fs}}]}}
    if label:
        lyr["showLabels"] = True
    return lyr


def catch_map_json(route):
    merc = lambda pts: [list(_xy(lat, lon)) for lon, lat in pts]
    sls = lambda c, w, style="esriSLSSolid": {"type": "esriSLS", "style": style, "color": c, "width": w}
    zone = _fc("zone", "Where the spring's water comes from (approx.)", "esriGeometryPolygon",
               [({"rings": [merc(CATCHMENT)]}, "")],
               {"type": "esriSFS", "style": "esriSFSSolid", "color": [31, 181, 201, 95],
                "outline": sls([255, 255, 255, 230], 2)})
    flow = _fc("flow", "Underground flow", "esriGeometryPolyline",
               [({"paths": [merc(FLOW)]}, "50 to 100 years underground")],
               sls([255, 255, 255, 255], 2.5, "esriSLSDash"), True, "esriServerLinePlacementAboveAlong")
    walk = _fc("walkline", "Te Waihou Walkway", "esriGeometryPolyline", [({"paths": [merc(route)]}, "")],
               sls([255, 170, 0, 255], 3))
    x1, y1 = _xy(-38.0361, 175.8357)
    x2, y2 = _xy(*DIVIDE)
    pts = _fc("places", "Places", "esriGeometryPoint",
              [({"x": x1, "y": y1}, "Blue Spring"), ({"x": x2, "y": y2}, "Mamaku Plateau")],
              {"type": "esriSMS", "style": "esriSMSCircle", "size": 11, "color": [31, 181, 201, 255],
               "outline": {"color": [255, 255, 255, 255], "width": 2}},
              True, "esriServerPointLabelPlacementAboveCenter")
    xs = [p[0] for p in merc(CATCHMENT)]
    ys = [p[1] for p in merc(CATCHMENT)]
    return {"operationalLayers": [zone, walk, flow, pts],
            "baseMap": tour_map_json(route)["baseMap"], "spatialReference": SR,
            "initialState": {"viewpoint": {"targetGeometry": {"spatialReference": SR, "xmin": min(xs) - 2500,
                                                              "ymin": min(ys) - 2500, "xmax": max(xs) + 2500,
                                                              "ymax": max(ys) + 2500}}},
            "version": "2.31", "authoringApp": "sw_storymap_builder", "authoringAppVersion": "4"}


def make_catch_map(gis, route):
    me = gis.users.me.username
    data = json.dumps(catch_map_json(route))
    hits = [h for h in gis.content.search(f'title:"{CATCH_TITLE}" AND owner:{me}', item_type="Web Map", max_items=10)
            if h.title == CATCH_TITLE]
    if hits:
        hits[0].update(data=data)
        return hits[0]
    return gis.content.folders.get(FOLDER).add({"title": CATCH_TITLE, "type": "Web Map", "tags": TAGS, "text": data,
                                                "snippet": "Approximate area that feeds the Blue Spring"}).result()


def catch_view(catch_map):
    from arcgis.apps.storymap import Map as StoryMapMap
    m = StoryMapMap(item=catch_map)
    s._PENDING.append(("map", m, s.mercator_extent(-38.078, 175.958, 14), 14,
                       "Map: the area that feeds the Blue Spring stretches about 22 km east to the Mamaku Plateau"))
    return m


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


def _hosted(gis, title, geojson, snippet):
    """Find or publish a small hosted feature layer from GeoJSON."""
    import tempfile
    me = gis.users.me.username
    hits = [h for h in gis.content.search(f'title:"{title}" AND owner:{me}', item_type="Feature Layer", max_items=5)
            if h.title == title]
    if hits:
        return hits[0]
    slug = "".join(ch if ch.isalnum() else "_" for ch in title.lower()).strip("_")
    path = os.path.join(tempfile.mkdtemp(), slug + ".geojson")
    json.dump(geojson, open(path, "w"))
    src = gis.content.folders.get(FOLDER).add({"title": title, "type": "GeoJson", "tags": TAGS, "snippet": snippet},
                                              file=path).result()
    fl = src.publish()
    fl.move(FOLDER)
    return fl


def make_catch_layers(gis):
    """Hosted layers for the catchment map, then point the catchment web map at them."""
    feat = lambda geom, name: {"type": "Feature", "properties": {"name": name}, "geometry": geom}
    zone = _hosted(gis, "Te Waihou - Blue Spring catchment (approx)", {"type": "FeatureCollection", "features": [
        feat({"type": "Polygon", "coordinates": [CATCHMENT]}, "Where the spring's water comes from")]},
        "Approximate, after GNS Science / WRC TR 2012/16 Fig 4.5")
    flow = _hosted(gis, "Te Waihou - underground flow (illustrative)", {"type": "FeatureCollection", "features": [
        feat({"type": "LineString", "coordinates": FLOW}, "50 to 100 years underground")]}, "Illustrative only")
    places = _hosted(gis, "Te Waihou - catchment places", {"type": "FeatureCollection", "features": [
        feat({"type": "Point", "coordinates": [175.8357, -38.0361]}, "Blue Spring"),
        feat({"type": "Point", "coordinates": [DIVIDE[1], DIVIDE[0]]}, "Mamaku Plateau")]}, "Labels for the catchment map")
    me = gis.users.me.username
    route = [h for h in gis.content.search(f'title:"{ROUTE_TITLE}" AND owner:{me}', item_type="Feature Layer",
                                           max_items=5) if h.title == ROUTE_TITLE][0]
    sls = lambda c, w, style="esriSLSSolid": {"type": "esriSLS", "style": style, "color": c, "width": w}
    label = lambda placement: [{"labelExpressionInfo": {"expression": "$feature.name"}, "labelPlacement": placement,
                                "symbol": {"type": "esriTS", "color": [255, 255, 255, 255],
                                           "haloColor": [11, 42, 74, 255], "haloSize": 1.5,
                                           "font": {"family": "Arial", "size": 12, "weight": "bold"}}}]
    def lyr(lid, title, item, symbol, labels=None):
        d = {"id": lid, "title": title, "url": item.layers[0].url, "itemId": item.id, "layerType": "ArcGISFeatureLayer",
             "visibility": True, "opacity": 1, "disablePopup": True,
             "layerDefinition": {"drawingInfo": {"renderer": {"type": "simple", "symbol": symbol}}}}
        if labels:
            d["layerDefinition"]["drawingInfo"]["labelingInfo"] = labels
            d["showLabels"] = True
        return d
    ops = [
        lyr("zone", "Where the spring's water comes from (approx.)", zone,
            {"type": "esriSFS", "style": "esriSFSSolid", "color": [31, 181, 201, 95],
             "outline": sls([255, 255, 255, 230], 2)}),
        lyr("walkline", "Te Waihou Walkway", route, sls([255, 170, 0, 255], 3)),
        lyr("flow", "Underground flow", flow, sls([255, 255, 255, 255], 2.5, "esriSLSDash"),
            label("esriServerLinePlacementAboveAlong")),
        lyr("places", "Places", places, {"type": "esriSMS", "style": "esriSMSCircle", "size": 11,
                                         "color": [31, 181, 201, 255], "outline": {"color": [255, 255, 255, 255], "width": 2}},
            label("esriServerPointLabelPlacementAboveCenter")),
    ]
    m = [h for h in gis.content.search(f'title:"{CATCH_TITLE}" AND owner:{me}', item_type="Web Map", max_items=5)
         if h.title == CATCH_TITLE][0]
    data = m.get_data()
    data["operationalLayers"] = ops
    m.update(data=json.dumps(data))
    print("Catchment map", m.id, "now uses hosted layers", zone.id, flow.id, places.id)
    return m



# ---------- 3D: the water's path under the plateau ----------------------------------
SCENE_TITLE = "Te Waihou StoryMap - under the plateau (3D)"
# Illustrative underground path: 76 points every ~300 m from Mamaku (rain soaks in) to the spring.
# Heights are metres above sea level, kept 35-130 m+ below World Elevation ground (sampled Dec 2026).
DROPS = [[176.07725,-38.1017],[176.07385,-38.1014],[176.07046,-38.1011],[176.06706,-38.10081],[176.06366,-38.10051],[176.06027,-38.10021],[176.05687,-38.09991],[176.05347,-38.09961],[176.05007,-38.09932],[176.04668,-38.09902],[176.04328,-38.09872],[176.03985,-38.09826],[176.03642,-38.0978],[176.03299,-38.09734],[176.02956,-38.09688],[176.02613,-38.09642],[176.02269,-38.09595],[176.01926,-38.09549],[176.01583,-38.09503],[176.0124,-38.09457],[176.00897,-38.09411],[176.00554,-38.09365],[176.00211,-38.09295],[175.99868,-38.09224],[175.99525,-38.09154],[175.99182,-38.09083],[175.98839,-38.09013],[175.98495,-38.08942],[175.98152,-38.08872],[175.97809,-38.08801],[175.97466,-38.08731],[175.97123,-38.0866],[175.9678,-38.0859],[175.96466,-38.0851],[175.96151,-38.08431],[175.95837,-38.08352],[175.95522,-38.08272],[175.95208,-38.08192],[175.94893,-38.08113],[175.94579,-38.08034],[175.94264,-38.07954],[175.93949,-38.07874],[175.93635,-38.07795],[175.9332,-38.07716],[175.93006,-38.07636],[175.92704,-38.07532],[175.92402,-38.07427],[175.921,-38.07323],[175.91798,-38.07218],[175.91496,-38.07114],[175.91194,-38.0701],[175.90892,-38.06905],[175.9059,-38.06801],[175.90288,-38.06696],[175.89986,-38.06592],[175.89692,-38.06459],[175.89399,-38.06327],[175.89105,-38.06194],[175.88812,-38.06062],[175.88518,-38.05929],[175.88225,-38.05797],[175.87931,-38.05664],[175.87638,-38.05532],[175.87344,-38.05399],[175.87061,-38.05268],[175.86778,-38.05138],[175.86495,-38.05007],[175.86212,-38.04877],[175.85929,-38.04747],[175.85646,-38.04616],[175.85363,-38.04486],[175.8508,-38.04355],[175.84778,-38.04206],[175.84476,-38.04057],[175.84174,-38.03908],[175.8357,-38.0361]]
DROPS_Z = [576, 537, 511, 488, 466, 446, 426, 408, 390, 372, 355, 339, 323, 307, 292, 278, 264, 250, 236, 223, 210, 198, 186, 175, 163, 152, 142, 132, 122, 113, 104, 95, 87, 79, 71, 64, 57, 51, 44, 39, 33, 28, 24, 20, 16, 12, 9, 6, 4, 2, 0, -1, -2, -3, -3, -3, -2, -1, 0, 2, 4, 6, 9, 12, 16, 20, 25, 30, 36, 42, 50, 58, 67, 78, 93, 119]
SCENE_CAM = (-38.072, 175.925, 20, 350, 9500, 66)   # target lat, lon, heading, ground, height, tilt
WORLD_ELEVATION_URL = "https://elevation3d.arcgis.com/arcgis/rest/services/WorldElevation3D/Terrain3D/ImageServer"
_SCENE_VIEWS = []


def make_drops_layer(gis):
    feats = [{"type": "Feature", "properties": {"name": "", "z": z, "seq": i},
              "geometry": {"type": "Point", "coordinates": p}} for i, (p, z) in enumerate(zip(DROPS, DROPS_Z))]
    return _hosted(gis, "Te Waihou - underground path (illustrative)", {"type": "FeatureCollection", "features": feats},
                   "Illustrative path of groundwater from the Mamaku Plateau to the Blue Spring")


def _find_fl(gis, title):
    me = gis.users.me.username
    return [h for h in gis.content.search(f'title:"{title}" AND owner:{me}', item_type="Feature Layer", max_items=5)
            if h.title == title][0]


def scene_json(zone, route, drops, places):
    def lyr(lid, title, item, renderer, elev, extra=None):
        d = {"id": lid, "title": title, "url": item.layers[0].url, "itemId": item.id,
             "layerType": "ArcGISFeatureLayer", "visibility": True, "opacity": 1, "disablePopup": True,
             "elevationInfo": elev, "layerDefinition": {"drawingInfo": {"renderer": renderer}}}
        d.update(extra or {})
        return d
    simple = lambda sym: {"type": "simple", "symbol": sym}
    drape = {"mode": "onTheGround"}
    label = [{"labelExpressionInfo": {"expression": "$feature.name"}, "labelPlacement": "above-center",
              "symbol": {"type": "LabelSymbol3D", "symbolLayers": [{
                  "type": "Text", "material": {"color": [255, 255, 255, 255]}, "size": 14,
                  "halo": {"color": [11, 42, 74, 255], "size": 1.5}, "font": {"family": "Arial", "weight": "bold"}}]}}]
    ops = [
        lyr("zone", "Where the spring's water comes from (approx.)", zone, simple({
            "type": "PolygonSymbol3D", "symbolLayers": [{"type": "Fill", "material": {"color": [31, 181, 201, 70]},
                                                         "outline": {"color": [255, 255, 255, 220], "size": 1.5}}]}),
            drape),
        lyr("walk", "Te Waihou Walkway", route, simple({
            "type": "LineSymbol3D", "symbolLayers": [{"type": "Line", "material": {"color": [255, 170, 0, 255]},
                                                      "size": 3}]}), drape),
        lyr("drops", "Underground path (illustrative)", drops, simple({
            "type": "PointSymbol3D", "symbolLayers": [{"type": "Object", "resource": {"primitive": "sphere"},
                                                       "material": {"color": [90, 225, 255, 255]},
                                                       "width": 170, "depth": 170, "height": 170, "anchor": "center"}]}),
            {"mode": "absoluteHeight", "featureExpressionInfo": {"expression": "$feature.z"}, "unit": "meters"}),
        lyr("places", "Places", places, simple({
            "type": "PointSymbol3D", "symbolLayers": [{"type": "Icon", "resource": {"primitive": "circle"},
                                                       "material": {"color": [31, 181, 201, 255]}, "size": 12,
                                                       "outline": {"color": [255, 255, 255, 255], "size": 2}}]}),
            {"mode": "relativeToGround"}, {"showLabels": True}),
    ]
    ops[3]["layerDefinition"]["drawingInfo"]["labelingInfo"] = label
    cam, target, dist = _camera(SCENE_CAM[0], SCENE_CAM[1], SCENE_CAM[2], SCENE_CAM[3], SCENE_CAM[4], SCENE_CAM[5])
    return {
        "operationalLayers": ops,
        "baseMap": {"id": "imagery", "title": "Imagery", "baseMapLayers": [{
            "id": "World_Imagery", "title": "World Imagery", "layerType": "ArcGISTiledMapServiceLayer",
            "url": "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer",
            "visibility": True, "opacity": 1}]},
        "ground": {"layers": [{"id": "globalElevation", "title": "Terrain3D",
                               "layerType": "ArcGISTiledElevationServiceLayer",
                               "url": WORLD_ELEVATION_URL, "visibility": True}],
                   "transparency": 45, "navigationConstraint": {"type": "none"}},
        "spatialReference": SR, "viewingMode": "global",
        "initialState": {"environment": {"lighting": {"type": "sun", "directShadowsEnabled": False}},
                         "viewpoint": {"camera": cam}},
        "version": "1.32", "authoringApp": "sw_storymap_builder", "authoringAppVersion": "4"}


def make_catch_scene(gis):
    me = gis.users.me.username
    cmap = [h for h in gis.content.search(f'title:"{CATCH_TITLE}" AND owner:{me}', item_type="Web Map", max_items=5)
            if h.title == CATCH_TITLE][0]
    ids = {l["id"]: l.get("itemId") for l in cmap.get_data()["operationalLayers"]}
    zone, places, route = (gis.content.get(ids[k]) for k in ("zone", "places", "walkline"))
    drops = make_drops_layer(gis)
    data = json.dumps(scene_json(zone, route, drops, places))
    me = gis.users.me.username
    hits = [h for h in gis.content.search(f'title:"{SCENE_TITLE}" AND owner:{me}', item_type="Web Scene", max_items=5)
            if h.title == SCENE_TITLE]
    if hits:
        hits[0].update(data=data)
        sc = hits[0]
    else:
        sc = gis.content.folders.get(FOLDER).add({
            "title": SCENE_TITLE, "type": "Web Scene", "tags": TAGS, "text": data,
            "typeKeywords": "ViewingMode-Global",
            "snippet": "3D view of the groundwater path from the Mamaku Plateau to the Blue Spring"}).result()
    print("Scene:", sc.id)
    return sc


def scene_view(scene):
    from arcgis.apps.storymap import Map as StoryMapMap
    m = StoryMapMap(item=scene)
    _SCENE_VIEWS.append(m)
    return m


def _apply_scene_views(story):
    cam, target, dist = _camera(SCENE_CAM[0], SCENE_CAM[1], SCENE_CAM[2], SCENE_CAM[3], SCENE_CAM[4], SCENE_CAM[5])
    for m in _SCENE_VIEWS:
        scale = dist * 3.8
        w = scale * 0.42
        data = story._properties["nodes"][m._node]["data"]
        data.pop("camera", None)
        data["viewPlacement"] = "extent"
        data["center"] = target
        data["zoom"] = math.log2(591657527.591555 / scale)
        data["extent"] = {"spatialReference": SR, "xmin": target["x"] - w / 2, "ymin": target["y"] - w * 0.28,
                          "xmax": target["x"] + w / 2, "ymax": target["y"] + w * 0.28}
        data["viewpoint"] = {"rotation": (360 - cam["heading"]) % 360, "scale": scale,
                             "targetGeometry": target, "camera": cam}
        m.alt_text = ("3D view: rain soaks into the Mamaku Plateau and travels underground for 50 to 100 years "
                      "to the Blue Spring, about 22 km away")
    _SCENE_VIEWS.clear()
