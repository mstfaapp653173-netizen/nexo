"""Simulates two players against the real SQL functions, as the anon role."""
import json, time, psycopg2

def conn():
    c = psycopg2.connect(host="/tmp", user="postgres", dbname="postgres")
    c.autocommit = True
    cur = c.cursor(); cur.execute("set role anon")
    return cur

A, B, ADMIN = conn(), conn(), psycopg2.connect(host="/tmp", user="postgres", dbname="postgres")
ADMIN.autocommit = True; adm = ADMIN.cursor()

def rpc(cur, fn, *args):
    ph = ",".join(["%s"] * len(args))
    cur.execute(f"select public.{fn}({ph})", args)
    return cur.fetchone()[0]

def expect_err(cur, fn, *args, msg):
    try:
        rpc(cur, fn, *args); raise AssertionError(f"{fn} should fail with {msg}")
    except psycopg2.Error as e:
        assert msg in str(e), e

def room(cur, code):
    cur.execute("select status, round_no, drawer_id, word_hint, last_word, last_result from dg_rooms where code=%s", (code,))
    return cur.fetchone()

def players(cur, code):
    cur.execute("select p.id, p.name, p.score, p.correct_count, p.drawings_guessed from dg_players p join dg_rooms r on r.id=p.room_id where r.code=%s order by seat", (code,))
    return cur.fetchall()

ok = lambda m: print("  ✔", m)

# 1. create room
a = rpc(A, "dg_create_room", "مصطفى", 5, 60, "easy"); code = a["code"]
assert len(code) == 5; ok(f"room created {code}")
expect_err(B, "dg_start_game", code, a["token"] + "x", msg="unauthorized"); ok("bad token rejected")
expect_err(A, "dg_start_game", code, a["token"], msg="need_two_players"); ok("cannot start alone")

# 2. second player joins (lower-case code works)
b = rpc(B, "dg_join_room", code.lower(), "حبيبتي"); ok("player 2 joined")
expect_err(conn(), "dg_join_room", code, "ثالث", msg="room_full"); ok("third player rejected")
assert rpc(B, "dg_rejoin", code, b["token"])["player_id"] == b["player_id"]; ok("rejoin with token works")

# 3. start
rpc(A, "dg_start_game", code, a["token"])
st = room(A, code); assert st[0] == "drawing" and st[1] == 1 and st[2] == a["player_id"]; ok("round 1: host draws")
assert st[4] is None and st[3] and "_" in st[3]; ok(f"guesser sees only hint: {st[3]}")
assert rpc(B, "dg_get_word", code, b["token"]) is None; ok("guesser cannot fetch word")
w = rpc(A, "dg_get_word", code, a["token"]); word = w["word"]; ok(f"drawer gets word: {word}")

# drawer cannot leak the word in chat
assert rpc(A, "dg_send", code, a["token"], f"الجواب {word}")["result"] == "blocked"; ok("drawer leak blocked")
time.sleep(0.45)
assert rpc(B, "dg_send", code, b["token"], "زرافة فضائية")["result"] == "wrong"; ok("wrong guess")
time.sleep(0.45)
# a near-miss: drop the last letter of a 3+ letter word or add one
near = word + "ن"
r = rpc(B, "dg_send", code, b["token"], near)["result"]; assert r == "close", r; ok(f"near miss '{near}' -> close")
B.execute("select kind, body from dg_messages m join dg_rooms r on r.id=m.room_id where r.code=%s and kind in ('guess','close','correct')", (code,))
msgs = B.fetchall(); assert all(word != body for _, body in msgs); ok("word not in chat history")
time.sleep(0.45)
# 4/5. correct guess with diacritics / alef variants / 'ال' prefix
guess = "ال" + word.replace("ا", "أ", 1) if " " not in word else word
res = rpc(B, "dg_send", code, b["token"], guess); assert res["result"] == "correct", (guess, res); ok(f"'{guess}' accepted as correct, +{res['points']}")
st = room(A, code); assert st[0] == "round_end" and st[4] == word; ok("round_end + word revealed")
ps = players(A, code); assert ps[1][2] > 150 and ps[0][2] > 75 and ps[1][3] == 1 and ps[0][4] == 1; ok(f"scores: {[(p[1], p[2]) for p in ps]}")

# 6. role swap via tick after next_at
assert rpc(A, "dg_tick", code, a["token"]) == "round_end"; ok("tick before next_at does nothing")
adm.execute("update dg_rooms set next_at = now() - interval '1 s' where code=%s", (code,))
assert rpc(B, "dg_tick", code, b["token"]) == "next"
st = room(A, code); assert st[1] == 2 and st[2] == b["player_id"]; ok("round 2: roles swapped")
assert rpc(A, "dg_get_word", code, a["token"]) is None and rpc(B, "dg_get_word", code, b["token"])["word"]; ok("word now only for player 2")
w1 = rpc(B, "dg_get_word", code, b["token"])["word"]
w2 = rpc(B, "dg_change_word", code, b["token"])["word"]; ok(f"change word {w1} -> {w2}")
expect_err(B, "dg_change_word", code, b["token"], msg="no_changes_left"); ok("only one change allowed")

# timeout -> no points
adm.execute("update dg_rooms set ends_at = now() - interval '1 s' where code=%s", (code,))
before = [p[2] for p in players(A, code)]
assert rpc(A, "dg_tick", code, a["token"]) == "round_end"
st = room(A, code); assert st[5]["guessed"] is False and st[4] == w2
assert [p[2] for p in players(A, code)] == before; ok("timeout: no points, word revealed")

# play remaining rounds quickly to the end
for rnd in range(3, 6):
    adm.execute("update dg_rooms set next_at = now() - interval '1 s' where code=%s", (code,))
    rpc(A, "dg_tick", code, a["token"])
    st = room(A, code); drawer_tok, guesser = (a, B) if st[2] == a["player_id"] else (b, A)
    gtok = b if guesser is B else a
    word = rpc(A if drawer_tok is a else B, "dg_get_word", code, drawer_tok["token"])["word"]
    time.sleep(0.45)
    assert rpc(guesser, "dg_send", code, gtok["token"], word)["result"] == "correct"
adm.execute("update dg_rooms set next_at = now() - interval '1 s' where code=%s", (code,))
rpc(A, "dg_tick", code, a["token"])
st = room(A, code); assert st[0] == "finished" and st[1] == 5; ok("7. match finished after 5 rounds")
ps = players(A, code); ok(f"final: {[(p[1], p[2], p[3], p[4]) for p in ps]}")

# rematch
rpc(B, "dg_start_game", code, b["token"])
st = room(A, code); assert st[0] == "drawing" and st[1] == 1 and all(p[2] == 0 for p in players(A, code)); ok("rematch resets scores")

# leave
rpc(B, "dg_leave", code, b["token"])
st = room(A, code); assert st[0] == "lobby" and len(players(A, code)) == 1; ok("leave -> back to lobby")
print("ALL TESTS PASSED")
