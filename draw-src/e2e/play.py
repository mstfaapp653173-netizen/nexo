"""Two phones play a full match against the real SQL through the local relay."""
import re, subprocess, time
from playwright.sync_api import sync_playwright, expect

URL = "http://localhost:4173/"
SHOTS = "/home/claude/draw-guess/e2e/shots"
subprocess.run(["mkdir", "-p", SHOTS])

def sql(q):
    subprocess.run(["psql", "-h", "/tmp", "-U", "postgres", "-qc", q], check=True, capture_output=True)

def ink(page):
    """number of non-white pixels on the board"""
    return page.evaluate("""() => { const c = document.querySelector("#root canvas"); const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      let n=0; for (let i=0;i<d.length;i+=16) if (d[i]<240||d[i+1]<240||d[i+2]<240) n++; return n }""")

def draw(page, pts):
    box = page.locator("#root canvas").bounding_box()
    page.mouse.move(box["x"] + box["width"] * pts[0][0], box["y"] + box["height"] * pts[0][1])
    page.mouse.down()
    for x, y in pts[1:]:
        page.mouse.move(box["x"] + box["width"] * x, box["y"] + box["height"] * y, steps=6)
    page.mouse.up()

def ok(m): print("  ✔", m, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    phone = dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ar")
    A = b.new_context(**phone).new_page()
    B = b.new_context(**phone).new_page()
    errors = []
    for pg_ in (A, B): pg_.on("pageerror", lambda e: errors.append(str(e)))

    # 1. create room
    A.goto(URL); A.wait_for_timeout(600); A.screenshot(path=f"{SHOTS}/1-home.png", full_page=True)
    A.get_by_text("إنشاء غرفة").first.click()
    A.get_by_placeholder("مثلاً: مصطفى").fill("مصطفى")
    A.get_by_role("button", name="5", exact=True).click()
    A.get_by_text("إنشاء الغرفة").click()
    A.wait_for_url(re.compile(r"#/room/"))
    code = A.url.split("/room/")[1]
    expect(A.get_by_text("بانتظار اللاعب الثاني…").first).to_be_visible()
    ok(f"1. room created: {code}")

    # 2. second phone joins via link
    B.goto(f"{URL}#/room/{code}")
    B.get_by_placeholder("مثلاً: سارة").fill("حبيبتي")
    B.get_by_text("ادخل والعب").click()
    expect(A.get_by_text("حبيبتي").first).to_be_visible(timeout=5000)
    expect(B.get_by_text("مصطفى").first).to_be_visible()
    expect(A.get_by_text("متصل الآن")).to_have_count(2, timeout=5000)
    A.screenshot(path=f"{SHOTS}/2-lobby.png", full_page=True)
    ok("2. second player joined, both online")

    # settings sync: host switches category, guest sees it
    A.locator("select").select_option("easy")
    expect(B.locator("select")).to_have_value("easy", timeout=5000)
    ok("   settings synced live")

    # start
    A.get_by_text("ابدأ اللعب").click()
    expect(A.get_by_text("ارسم:")).to_be_visible(timeout=5000)
    expect(B.get_by_placeholder("اكتب تخمينك هنا…")).to_be_visible()
    word = A.locator("span.font-display.text-2xl.text-violet-700").inner_text()
    assert word not in B.content(), "secret word leaked into guesser DOM"
    ok(f"   round 1 started — drawer sees '{word}', guesser DOM has no word")

    # 3. drawing sync
    draw(A, [(0.2, 0.3), (0.5, 0.5), (0.8, 0.3)])
    draw(A, [(0.3, 0.7), (0.7, 0.7)])
    B.wait_for_timeout(700)
    ia, ib = ink(A), ink(B)
    assert ib > 50 and abs(ia - ib) / ia < 0.25, (ia, ib)
    ok(f"3. drawing synced (ink A={ia}, B={ib})")
    A.get_by_label("تراجع").click(); B.wait_for_timeout(500)
    ib2 = ink(B); assert ib2 < ib, (ib, ib2); ok(f"   undo synced ({ib} → {ib2})")
    A.screenshot(path=f"{SHOTS}/3-drawer.png"); B.screenshot(path=f"{SHOTS}/3-guesser.png")

    # reconnect: guesser reloads and gets the picture back
    B.reload(); B.wait_for_timeout(1500)
    assert ink(B) > 30, ink(B); expect(B.get_by_placeholder("اكتب تخمينك هنا…")).to_be_visible()
    ok("   guesser reload → rejoined automatically, picture restored")

    # 4. guesses
    B.get_by_placeholder("اكتب تخمينك هنا…").fill("ديناصور فضائي")
    B.get_by_role("button", name="خمّن").click()
    expect(A.get_by_text("ديناصور فضائي")).to_be_visible(timeout=5000)
    ok("4. wrong guess delivered to drawer")
    B.wait_for_timeout(500)
    B.get_by_placeholder("اكتب تخمينك هنا…").fill(word)
    B.get_by_role("button", name="خمّن").click()
    expect(B.get_by_text("الكلمة كانت").first).to_be_visible(timeout=5000)
    expect(A.get_by_text("الكلمة كانت").first).to_be_visible(timeout=5000)
    B.wait_for_timeout(400); B.screenshot(path=f"{SHOTS}/4-correct.png")
    ok("   correct guess detected server-side, both see round result")

    # 5. points
    sa = int(A.locator(".animate-pop.font-display.text-2xl").nth(0).inner_text())
    sb = int(A.locator(".animate-pop.font-display.text-2xl").nth(1).inner_text())
    assert sb > 150 and sa > 70, (sa, sb); ok(f"5. scores: drawer {sa}, guesser {sb}")

    # 6. role swap
    sql(f"update dg_rooms set next_at = now() where code = '{code}'")
    expect(B.get_by_text("ارسم:")).to_be_visible(timeout=8000)
    expect(A.get_by_placeholder("اكتب تخمينك هنا…")).to_be_visible()
    assert ink(A) < 30 and ink(B) < 30, "board should be blank in a new round"
    ok("6. roles swapped, board cleared")

    # timeout round
    sql(f"update dg_rooms set ends_at = now() where code = '{code}'")
    expect(A.get_by_text("انتهى الوقت!").first).to_be_visible(timeout=8000)
    ok("   time-up round shows word, no points")

    # play out rounds 3..5
    for rnd in range(3, 6):
        sql(f"update dg_rooms set next_at = now() where code = '{code}'")
        A.wait_for_timeout(2500)
        drawer, guesser = (A, B) if A.get_by_text("ارسم:").is_visible() else (B, A)
        expect(drawer.get_by_text("ارسم:")).to_be_visible(timeout=5000)
        w = drawer.locator("span.font-display.text-2xl.text-violet-700").inner_text()
        draw(drawer, [(0.4, 0.4), (0.6, 0.6)])
        guesser.get_by_placeholder("اكتب تخمينك هنا…").fill(w)
        guesser.get_by_role("button", name="خمّن").click()
        expect(guesser.get_by_text("الكلمة كانت").first).to_be_visible(timeout=5000)
        ok(f"   round {rnd} played")

    # 7. results
    sql(f"update dg_rooms set next_at = now() where code = '{code}'")
    expect(A.get_by_text("العب مرة أخرى")).to_be_visible(timeout=8000)
    expect(B.get_by_text("العب مرة أخرى")).to_be_visible(timeout=8000)
    A.wait_for_timeout(1500); A.screenshot(path=f"{SHOTS}/7-results.png", full_page=True)
    ok("7. match finished, results on both phones")

    B.get_by_text("العب مرة أخرى").click()
    expect(A.get_by_text("الجولة 1/5")).to_be_visible(timeout=6000)
    ok("   rematch started with same players")

    # desktop layout snapshot
    D = b.new_context(viewport={"width": 1280, "height": 800}).new_page()
    D.goto(URL); D.wait_for_timeout(500); D.screenshot(path=f"{SHOTS}/8-desktop-home.png")

    assert not errors, errors
    print("E2E PASSED")
    b.close()
