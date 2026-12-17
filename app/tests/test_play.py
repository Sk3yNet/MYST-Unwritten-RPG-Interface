import re

import pytest
from fastapi.testclient import TestClient

from unwritten import modules, rules, suggest

from .test_web import GM, P1, P2, get, h, post, setup_table


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.sqlite"))
    monkeypatch.delenv("DEV_USER", raising=False)
    from unwritten.main import app
    with TestClient(app) as c:
        yield c


def loaded(c):
    cid, chid = setup_table(c)
    post(c, f"/c/{cid}/ch/{chid}/field", P1, {"skill.Notice": "4", "skill.Research": "2", "high_concept": "Cartographer"})
    r = post(c, f"/c/{cid}/module", GM, {"slug": "flooded-archive"})
    assert r.headers["HX-Redirect"] == f"/c/{cid}/run"
    post(c, f"/c/{cid}/run/scene", GM, {"scene_id": "arrival"})
    return cid, chid


@pytest.mark.parametrize("slug", sorted(modules.available()))
def test_bundled_modules_are_valid(slug):
    m = modules.get(slug)
    assert m and not m.data.get("error"), modules.available()[slug].data.get("error")
    for mp in m.maps.values():
        svg = "" if modules.is_raster(mp) else m.file(mp["file"]).read_text()
        for aid, a in mp["areas"].items():
            assert modules.is_raster(mp) or f'data-area="{aid}"' in svg, (mp["id"], aid)
            for hid in a["handouts"]:
                assert hid in m.handouts, (aid, hid)
        for aid in mp["start_revealed"]:
            assert aid in mp["areas"]
    for s in m.scenes.values():
        for hid in s["handouts"]:
            assert hid in m.handouts, (s["id"], hid)
        for aid in s["reveal"]:
            assert aid in m.maps[s["map"]]["areas"], (s["id"], aid)
    npcs = {n["name"] for n in m.data.get("npcs", [])}
    for s in m.scenes.values():
        assert set(s["npcs"]) <= npcs, s["id"]
    # Every adventure introduces every tool, so a table can start with any of them.
    from unwritten import tools
    assert set(tools.where_unlocked(m)) == set(tools.TOOLS), sorted(set(tools.TOOLS) - set(tools.where_unlocked(m)))


def test_flooded_archive_shape():
    m = modules.get("flooded-archive")
    assert set(m.maps) == {"archive", "seleshva"} and len(m.scenes) == 5


def test_concordance_solution_is_consistent():
    """The final puzzle's clues must agree: dome direct view = what to set, reflection = twin = target."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("art", modules.campaigns_dir() / "concordance/source/art.py")
    art = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art)
    for elem, const, tone, ring, target in art.AGES:
        set_glyph = art.OPPOSITE[target]
        # what you see directly is the mirror image of the target, which must be the glyph to set
        path, mirrored = art.GLYPHS[target]
        seen = next(k for k, (p2, m2) in art.GLYPHS.items() if p2 == path and m2 != mirrored) if target != "ice" else "ice"
        assert seen == set_glyph, (const, target, seen)
    assert [t for *_x, t, _r, _g in art.AGES] == ["E", "C", "G", "D", "A"]
    # The Calendar Stone solution: turning ring k advances rings k and k+1.
    rings, turns = [1, 4, 0, 3, 2], [3, 2, 2, 4, 3]
    for k, n in enumerate(turns):
        for _ in range(n):
            rings[k] = (rings[k] + 1) % 5
            if k + 1 < 5:
                rings[k + 1] = (rings[k + 1] + 1) % 5
    assert rings == [4] * 5


def test_player_map_never_contains_hidden_areas():
    m = modules.get("flooded-archive")
    svg = modules.render_map(m, "archive", {"landing"}, gm=False)
    assert "Flooded Landing" in svg
    for hidden in ("Reading Hall", "Pump Room", "Sealed Vault", "Linking Alcove", "Curator"):
        assert hidden not in svg
    assert 'data-hot="hall"' in svg and 'data-hot="vault"' not in svg  # frontier only
    assert "A wide, dark hall" in svg  # the teaser, not the name
    gm = modules.render_map(m, "archive", {"landing"}, gm=True)
    assert "Sealed Vault" in gm and 'data-hot="vault"' in gm
    # Never the class "hidden": the stylesheet's .hidden utility would make it unclickable.
    assert 'class="hot fogged"' in gm and "hot hidden" not in gm


def test_frontier():
    m = modules.get("flooded-archive").maps["archive"]
    assert sorted(modules.frontier(m, {"landing"})) == ["hall", "pump"]
    assert "vault" in modules.frontier(m, {"landing", "hall", "study"})


def test_broken_module_is_reported(tmp_path, monkeypatch):
    bad = tmp_path / "bad"
    bad.mkdir()
    (bad / "campaign.yaml").write_text("title: Bad\nmaps:\n  - {id: Bad Id, file: x.svg}\n")
    monkeypatch.setenv("CAMPAIGNS_DIR", str(tmp_path))
    assert "error" in modules.available()["bad"].data
    assert modules.get("bad") is None


def test_load_and_start_scene(client):
    cid, chid = loaded(client)
    scene = get(client, f"/c/{cid}/frag/scene", P1).text
    assert "Knee-Deep and Rising" in scene and "The Flooded Landing" in scene
    party = get(client, f"/c/{cid}/frag/party", GM).text
    assert "Ilse Varga" in party and "Ilse Varga" not in get(client, f"/c/{cid}/frag/party", P1).text
    assert get(client, f"/c/{cid}/run", P1).status_code == 403
    page = get(client, f"/c/{cid}/run", GM).text
    assert "Read aloud" in page and "Ilse" in page


def test_player_pages_hold_no_spoilers(client):
    cid, chid = loaded(client)
    me = get(client, f"/c/{cid}/me", P1).text
    mp = get(client, f"/c/{cid}/me/frag/map", P1).text
    sg = get(client, f"/c/{cid}/me/frag/suggest", P1).text
    blob = me + mp + sg
    for spoiler in ("6177", "Ilse's initials", "hand's width", "Pump Room", "Sealed Vault", "gm_notes",
                    "Teshan sealed"):
        assert spoiler not in blob, spoiler
    assert "Follow the rope" in sg  # the revealed area's hooks become suggestions
    assert get(client, f"/c/{cid}/me/area/archive/vault", P1).status_code == 404
    assert get(client, f"/c/{cid}/run/area/archive/vault", P1).status_code == 403
    assert get(client, f"/c/{cid}/media/m:journal", P1).status_code == 404


def test_inspect_request_roll_reveals(client, monkeypatch):
    cid, chid = loaded(client)
    assert post(client, f"/c/{cid}/map/request", P1, {"map": "archive", "area": "vault",
                                                      "character_id": chid}).status_code == 400
    assert post(client, f"/c/{cid}/map/request", P1, {"map": "archive", "area": "pump",
                                                      "character_id": chid}).status_code == 200
    assert post(client, f"/c/{cid}/map/request", P1, {"map": "archive", "area": "pump",
                                                      "character_id": chid}).status_code == 400  # already asked
    reqs = get(client, f"/c/{cid}/run/frag/requests", GM).text
    rid = int(re.search(r"/request/(\d+)", reqs).group(1))
    post(client, f"/c/{cid}/request/{rid}", GM, {"op": "roll"})
    sg = get(client, f"/c/{cid}/me/frag/suggest", P1).text
    assert "calls for a roll" in sg and 'name="request_id"' in sg
    monkeypatch.setattr(rules, "roll_drama_dice", lambda rng=None: [1, 0, 0, 0])
    post(client, f"/c/{cid}/roll", P1, {"character_id": chid, "skill": "Notice", "action": "discover",
                                        "opposition": "1", "request_id": rid})
    mp = get(client, f"/c/{cid}/me/frag/map", P1).text
    assert "Pump Room" in mp
    assert "discovered The Pump Room" in get(client, f"/c/{cid}/frag/log", P1).text


def test_failed_roll_leaves_fog_and_gm_reveal(client, monkeypatch):
    cid, chid = loaded(client)
    post(client, f"/c/{cid}/map/call", GM, {"map": "archive", "area": "hall", "difficulty": "4",
                                            "skills": "Notice", "action": "discover"})
    rid = int(re.search(r'name="request_id" value="(\d+)"', get(client, f"/c/{cid}/me/frag/suggest", P1).text).group(1))
    monkeypatch.setattr(rules, "roll_drama_dice", lambda rng=None: [-1, -1, 0, 0])
    post(client, f"/c/{cid}/roll", P1, {"character_id": chid, "skill": "Notice", "action": "discover",
                                        "opposition": "4", "request_id": rid})
    assert "Reading Hall" not in get(client, f"/c/{cid}/me/frag/map", P1).text
    assert "Reveal (at a cost)" in get(client, f"/c/{cid}/run/frag/requests", GM).text
    post(client, f"/c/{cid}/map/reveal", GM, {"map": "archive", "area": "hall"})
    assert "Reading Hall" in get(client, f"/c/{cid}/me/frag/map", P1).text
    assert post(client, f"/c/{cid}/map/reveal", P1, {"map": "archive", "area": "stacks"}).status_code == 403


def test_handout_push_and_access(client):
    cid, chid = loaded(client)
    token = re.search(r"/join/([\w-]+)", get(client, f"/c/{cid}/gm", GM).text).group(1)
    post(client, f"/join/{token}", P2)
    post(client, f"/c/{cid}/handout/push", GM, {"key": "m:journal", "to": P1, "effect": "reveal"})
    ov = get(client, f"/c/{cid}/handout/current", P1).text
    assert "fx-reveal" in ov and "Teshan" in ov
    assert get(client, f"/c/{cid}/handout/current", P2).text == ""
    assert get(client, f"/c/{cid}/media/m:journal", P1).status_code == 200
    assert get(client, f"/c/{cid}/media/m:journal", P2).status_code == 404
    assert "Teshan" in get(client, f"/c/{cid}/handouts", P1).text
    post(client, f"/c/{cid}/handout/clear", GM)
    assert get(client, f"/c/{cid}/handout/current", P1).text == ""


def test_upload_handout(client):
    cid, _ = loaded(client)
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 64
    r = client.post(f"/c/{cid}/handout/upload", headers=h(GM), files={"file": ("door.png", png, "image/png")},
                    data={"caption": "The door"})
    assert r.status_code == 200
    bad = client.post(f"/c/{cid}/handout/upload", headers=h(GM), files={"file": ("x.svg", b"<svg/>", "image/svg+xml")})
    assert bad.status_code == 400
    assert client.post(f"/c/{cid}/handout/upload", headers=h(P1),
                       files={"file": ("door.png", png, "image/png")}).status_code == 403
    key = re.search(r'name="key" value="(u:[0-9a-f]+)"', get(client, f"/c/{cid}/run/frag/handouts", GM).text).group(1)
    assert get(client, f"/c/{cid}/media/{key}", P1).status_code == 404
    post(client, f"/c/{cid}/handout/push", GM, {"key": key})
    r = get(client, f"/c/{cid}/media/{key}", P1)
    assert r.status_code == 200 and r.content == png and r.headers["content-type"] == "image/png"


def test_suggestions_rules():
    ch = {"id": 1, "data": rules.normalize_character({**rules.blank_character("A"), "skills": {"Notice": 4},
                                                     "high_concept": "Cartographer", "drama_points": 0})}
    ch["data"]["consequences"][0]["text"] = "Twisted Ankle"
    scene = {"aspects": [{"text": "Slick", "free": 1}]}
    area = {"hooks": [{"text": "Look up", "skill": "Notice", "action": "discover"}]}
    out = suggest.for_player(ch, scene, area, ["A dark stair"])
    kinds = [o["kind"] for o in out]
    assert kinds[:4] == ["area", "invoke", "explore", "heal"] and "dp" in kinds
    assert any("out of drama points" in o["title"] for o in out)
    assert suggest.compel_ideas([ch]) == [{"who": "A", "char_id": 1, "aspect": "Cartographer"}]


def test_guide_and_pages_render(client):
    cid, chid = loaded(client)
    for url, who in [("/guide", P1), (f"/c/{cid}/guide", GM), (f"/c/{cid}/me", GM), (f"/c/{cid}/run?map=seleshva", GM),
                     (f"/c/{cid}/run/area/archive/vault", GM), (f"/c/{cid}/run/frag/compels", GM),
                     (f"/c/{cid}/gm", GM), (f"/c/{cid}/handouts", P1)]:
        assert get(client, url, who).status_code == 200, url


def test_gm_map_before_any_scene_and_bad_map_param(client):
    cid, _ = setup_table(client)
    post(client, f"/c/{cid}/module", GM, {"slug": "flooded-archive"})
    for url in (f"/c/{cid}/run/frag/map", f"/c/{cid}/run/frag/map?map=None", f"/c/{cid}/run?map=nope"):
        assert 'data-hot="vault"' in get(client, url, GM).text, url
    assert 'data-map="seleshva"' in get(client, f"/c/{cid}/run/frag/map?map=seleshva", GM).text


def test_illustrated_map_legend_and_mist():
    m = modules.get("concordance")
    svg = modules.render_map(m, "ice", {"arrival", "terrace"}, gm=False)
    assert "1. The Linking Ledge" in svg and "2. The Mirror Terrace" in svg
    for hidden in ("Hall of Telescopes", "Meltwater Cistern", "Star Archive", "Great Dome"):
        assert hidden not in svg, hidden
    assert 'fill="#dfe9f0"' in svg  # the Age's own mist color
    assert svg.index('class="fog"') < svg.index('class="map-banner"')  # the title stays above the fog
    gm = modules.render_map(m, "ice", set(), gm=True)
    assert "6. The Great Dome" in gm


def test_picture_map_is_fogged_on_the_server(tmp_path):
    """A painted map: players' copy of the picture has unrevealed areas painted over before it is sent."""
    from PIL import Image
    d = tmp_path / "painted"
    (d / "maps").mkdir(parents=True)
    Image.new("RGB", (400, 200), "#ff0000").save(d / "maps" / "art.png")
    (d / "campaign.yaml").write_text(
        "title: Painted\nmaps:\n  - id: m\n    file: maps/art.png\n    fog: '#0000ff'\n    legend: true\n"
        "    markers: true\n    clear: [[0, 0, 400, 10]]\n    areas:\n      - {id: a, name: Seen Place, shape: [0, 0, 150, 200], reveal: [0, 0, 200, 200], exits: [b]}\n"
        "      - {id: b, name: Secret Place, shape: [200, 0, 200, 200]}\n")
    mod = modules.load_module(d)
    assert mod.maps["m"]["size"] == (400, 200)
    body, kind = modules.map_picture(mod, "m", {"a"})
    assert kind == "image/jpeg"
    from io import BytesIO
    im = Image.open(BytesIO(body)).convert("RGB")
    r, g, b = im.getpixel((20, 100))
    assert r > 200 and b < 60          # inside the revealed area: the art
    r, g, b = im.getpixel((175, 100))
    assert r > 200 and b < 60          # past its shape but inside its wider `reveal`: the art too
    r, g, b = im.getpixel((380, 100))
    assert b > 200 and r < 60          # deep in the hidden area: solid fog
    r, g, b = im.getpixel((380, 1))
    assert r > 150 and b < 120         # the always-clear strip along the top
    assert modules.map_picture(mod, "m", None)[0] == (d / "maps" / "art.png").read_bytes()  # the GM: the original
    svg = modules.render_map(mod, "m", {"a"}, gm=False, image_url="/pic?v=1")
    assert 'href="/pic?v=1"' in svg and 'viewBox="0 0 400 200"' in svg
    assert "Seen Place" in svg and "Secret Place" not in svg
    assert modules.picture_version(mod, "m", {"a"}) != modules.picture_version(mod, "m", {"a", "b"})
    gm = modules.render_map(mod, "m", {"a"}, gm=True, image_url="/pic")
    assert "Secret Place" in gm


def test_tools_are_found_in_play(client):
    from unwritten import tools
    cid, chid = setup_table(client, tools="story")
    me = get(client, f"/c/{cid}/me", P1).text
    assert 'id="me-map"' not in me and 'id="roller"' not in me and "still out there" in me
    for path in ("deduction", "dni", "rules", "handouts"):
        assert "hasn’t found this yet" in get(client, f"/c/{cid}/{path}", P1).text, path
    assert f'href="/c/{cid}/dni"' not in me
    assert post(client, f"/c/{cid}/roll", P1, {"character_id": chid, "skill": "Notice"}).status_code == 403
    assert get(client, f"/c/{cid}/tools/intro", P1).text == ""
    # The GM always has everything.
    assert "Deduction" in get(client, f"/c/{cid}/deduction", GM).text

    post(client, f"/c/{cid}/module", GM, {"slug": "flooded-archive"})
    r = post(client, f"/c/{cid}/run/scene", GM, {"scene_id": "arrival"})
    assert "tools" in r.headers["HX-Trigger"]
    intro = get(client, f"/c/{cid}/tools/intro", P1).text
    assert "damp survey sheet" in intro and "The Drama Dice" in intro and "The Rules" in intro
    assert "Field Notes" not in intro
    assert get(client, f"/c/{cid}/tools/intro", GM).text == ""
    assert post(client, f"/c/{cid}/tools/seen", P1).headers["HX-Refresh"] == "true"
    assert get(client, f"/c/{cid}/tools/intro", P1).text == ""
    me = get(client, f"/c/{cid}/me", P1).text
    assert 'id="me-map"' in me and 'id="roller"' in me and 'id="me-suggest"' not in me
    assert get(client, f"/c/{cid}/rules", P1).status_code == 200 and "hasn’t found" not in get(client, f"/c/{cid}/rules", P1).text
    assert post(client, f"/c/{cid}/roll", P1, {"character_id": chid, "skill": "Notice"}).status_code == 200
    # Starting the scene again doesn't re-introduce what the table already has.
    post(client, f"/c/{cid}/run/scene", GM, {"scene_id": "arrival"})
    assert get(client, f"/c/{cid}/tools/intro", P1).text == ""

    # Using a tool introduces it: a compel, a handout, a deduction.
    post(client, f"/c/{cid}/compel", GM, {"character_id": chid, "aspect": "Curious", "text": "x"})
    post(client, f"/c/{cid}/handout/push", GM, {"key": "m:journal"})
    post(client, f"/c/{cid}/deduction/start", GM, {"question": "Where is Ilse?"})
    intro = get(client, f"/c/{cid}/tools/intro", P1).text
    assert "Compels" in intro and "Keepsakes" in intro and "Deductions" in intro
    assert "turns them against you" in intro  # the adventure's own introduction, from a later scene

    # The GM can unlock or lock by hand, or give the table everything.
    post(client, f"/c/{cid}/tools/unlock", GM, {"tool": "dni"})
    assert "counting table" in get(client, f"/c/{cid}/tools/intro", P1).text
    post(client, f"/c/{cid}/tools/lock", GM, {"tool": "rules"})
    assert "hasn’t found" in get(client, f"/c/{cid}/rules", P1).text
    assert post(client, f"/c/{cid}/tools/lock", P1, {"tool": "map"}).status_code == 403
    assert "Explorers’ tools" in get(client, f"/c/{cid}/run", GM).text
    post(client, f"/c/{cid}/tools/mode", GM, {"mode": "all"})
    assert "hasn’t found" not in get(client, f"/c/{cid}/rules", P1).text
    assert tools.unlocked({"tools_mode": "all"}, "map") and not tools.unlocked({"tools_mode": "story"}, "map")


def test_unlock_must_name_known_tools(tmp_path, monkeypatch):
    import shutil
    src = modules.campaigns_dir() / "stormreach"
    dst = tmp_path / "stormreach"
    shutil.copytree(src, dst)
    y = dst / "campaign.yaml"
    y.write_text(y.read_text().replace("          map: >", "          telescope: >", 1))
    with pytest.raises(modules.ModuleError):
        modules.load_module(dst)
