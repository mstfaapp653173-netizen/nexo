-- =====================================================================
--  ارسم وخمّن – Draw & Guess   |   Supabase schema
--  الصق هذا الملف كاملاً في: Supabase → SQL Editor → New query → Run
--  (يمكن تشغيله أكثر من مرة؛ سيعيد إنشاء الجداول من الصفر)
-- =====================================================================

create extension if not exists fuzzystrmatch with schema extensions;

drop table if exists public.dg_messages       cascade;
drop table if exists public.dg_player_secrets cascade;
drop table if exists public.dg_players        cascade;
drop table if exists public.dg_room_secrets   cascade;
drop table if exists public.dg_rooms          cascade;
drop table if exists public.dg_words          cascade;

-- ---------------------------------------------------------------- tables
create table public.dg_words (
  id       serial primary key,
  word     text not null,
  category text not null
);

create table public.dg_rooms (
  id               uuid primary key default gen_random_uuid(),
  code             text unique not null,
  status           text not null default 'lobby',   -- lobby | drawing | round_end | finished
  host_id          uuid,
  total_rounds     int  not null default 5,
  round_seconds    int  not null default 90,
  category         text not null default 'all',
  round_no         int  not null default 0,
  drawer_id        uuid,
  round_started_at timestamptz,
  ends_at          timestamptz,
  next_at          timestamptz,
  word_hint        text,            -- e.g. "_ _ _   _ _"  (no letters)
  word_changes     int  not null default 0,
  last_word        text,            -- revealed ONLY after a round ends
  last_result      jsonb,
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now()
);

create table public.dg_room_secrets (
  room_id  uuid primary key references public.dg_rooms(id) on delete cascade,
  word     text,
  word_id  int,
  used_ids int[] not null default '{}'
);

create table public.dg_players (
  id               uuid primary key default gen_random_uuid(),
  room_id          uuid not null references public.dg_rooms(id) on delete cascade,
  name             text not null,
  seat             int  not null,
  score            int  not null default 0,
  correct_count    int  not null default 0,   -- words this player guessed
  drawings_guessed int  not null default 0,   -- this player's drawings that got guessed
  rounds_drawn     int  not null default 0,
  total_guess_ms   bigint not null default 0,
  best_guess_ms    int,
  guesses_made     int  not null default 0,
  joined_at        timestamptz not null default now(),
  unique (room_id, seat)
);

create table public.dg_player_secrets (
  player_id uuid primary key references public.dg_players(id) on delete cascade,
  token     text not null
);

create table public.dg_messages (
  id         bigserial primary key,
  room_id    uuid not null references public.dg_rooms(id) on delete cascade,
  player_id  uuid,
  kind       text not null,     -- chat | guess | close | correct | system
  body       text not null default '',
  round_no   int,
  created_at timestamptz not null default now()
);
create index on public.dg_messages (room_id, id);
create index on public.dg_players (room_id);

-- ---------------------------------------------------------------- security
alter table public.dg_words          enable row level security;
alter table public.dg_rooms          enable row level security;
alter table public.dg_room_secrets   enable row level security;
alter table public.dg_players        enable row level security;
alter table public.dg_player_secrets enable row level security;
alter table public.dg_messages       enable row level security;

-- public, non-secret tables: read only
create policy dg_rooms_read    on public.dg_rooms    for select using (true);
create policy dg_players_read  on public.dg_players  for select using (true);
create policy dg_messages_read on public.dg_messages for select using (true);
-- secrets & words: no policy  => nobody can read them from the browser
revoke all on public.dg_words, public.dg_room_secrets, public.dg_player_secrets from anon, authenticated;
revoke insert, update, delete on public.dg_rooms, public.dg_players, public.dg_messages from anon, authenticated;
grant select on public.dg_rooms, public.dg_players, public.dg_messages to anon, authenticated;

-- realtime
do $$ begin
  if not exists (select 1 from pg_publication where pubname = 'supabase_realtime') then
    create publication supabase_realtime;
  end if;
  alter publication supabase_realtime add table public.dg_rooms, public.dg_players, public.dg_messages;
exception when duplicate_object then null;
end $$;

-- ---------------------------------------------------------------- helpers
create or replace function public.dg_norm(t text) returns text
language sql immutable as $$
  select trim(regexp_replace(
           regexp_replace(
             regexp_replace(
               translate(
                 regexp_replace(lower(coalesce(t,'')), '[ًٌٍَُِّْٰـ]', '', 'g'),
                 'أإآٱةىؤئ', 'اااايهيوي'),
               '[^[:alnum:] ]', ' ', 'g'),
             '(^| )ال([^ ]{2,})', '\1\2', 'g'),
           ' +', ' ', 'g'));
$$;

create or replace function public.dg_hint(w text) returns text
language sql immutable as $$
  select array_to_string(array(
           select case when ch = ' ' then ' ' else '_' end
           from regexp_split_to_table(w, '') as ch), ' ');
$$;

create or replace function public.dg_auth(p_code text, p_token text)
returns public.dg_players
language plpgsql security definer set search_path = public as $$
declare p public.dg_players;
begin
  select pl.* into p
  from public.dg_players pl
  join public.dg_rooms r on r.id = pl.room_id
  join public.dg_player_secrets s on s.player_id = pl.id
  where r.code = upper(p_code) and s.token = p_token;
  if not found then raise exception 'unauthorized'; end if;
  return p;
end $$;

create or replace function public.dg_pick_word(p_room uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r public.dg_rooms; s public.dg_room_secrets; w public.dg_words;
begin
  select * into r from public.dg_rooms where id = p_room;
  select * into s from public.dg_room_secrets where room_id = p_room;
  select * into w from public.dg_words
    where (r.category = 'all' or category = r.category)
      and not (id = any(s.used_ids))
    order by random() limit 1;
  if not found then
    update public.dg_room_secrets set used_ids = '{}' where room_id = p_room;
    select * into w from public.dg_words
      where (r.category = 'all' or category = r.category)
      order by random() limit 1;
    s.used_ids := '{}';
  end if;
  update public.dg_room_secrets
     set word = w.word, word_id = w.id, used_ids = array_append(s.used_ids, w.id)
   where room_id = p_room;
  update public.dg_rooms set word_hint = public.dg_hint(w.word) where id = p_room;
end $$;

create or replace function public.dg_next_round(p_room uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r public.dg_rooms; d public.dg_players;
begin
  select * into r from public.dg_rooms where id = p_room for update;
  if r.round_no >= r.total_rounds then
    update public.dg_rooms set status = 'finished', drawer_id = null, ends_at = null,
           next_at = null, word_hint = null, updated_at = now() where id = p_room;
    update public.dg_room_secrets set word = null where room_id = p_room;
    insert into public.dg_messages(room_id, kind, body, round_no)
      values (p_room, 'system', 'انتهت المباراة! 🏁', r.round_no);
    return;
  end if;
  -- alternate drawer by seat order
  select * into d from public.dg_players where room_id = p_room
    order by seat offset (r.round_no % 2) limit 1;
  if not found then
    select * into d from public.dg_players where room_id = p_room order by seat limit 1;
  end if;
  update public.dg_rooms set
    status = 'drawing', round_no = r.round_no + 1, drawer_id = d.id,
    round_started_at = now(), ends_at = now() + make_interval(secs => r.round_seconds),
    next_at = null, word_changes = 0, last_result = null, updated_at = now()
  where id = p_room;
  update public.dg_players set rounds_drawn = rounds_drawn + 1 where id = d.id;
  perform public.dg_pick_word(p_room);
  insert into public.dg_messages(room_id, kind, body, round_no)
    values (p_room, 'system', 'الجولة ' || (r.round_no + 1) || ' — ' || d.name || ' يرسم الآن ✏️', r.round_no + 1);
end $$;

create or replace function public.dg_end_round(p_room uuid, p_guesser uuid) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r public.dg_rooms; s public.dg_room_secrets;
        frac numeric; gp int := 0; dp int := 0; ms int; res jsonb;
begin
  select * into r from public.dg_rooms where id = p_room for update;
  select * into s from public.dg_room_secrets where room_id = p_room;
  if p_guesser is not null then
    frac := greatest(0, least(1, extract(epoch from (r.ends_at - now())) / r.round_seconds));
    gp := 50 + round(150 * frac);   -- 50..200 for the guesser
    dp := 25 + round(75 * frac);    -- 25..100 for the drawer
    ms := greatest(0, round(extract(epoch from (now() - r.round_started_at)) * 1000));
    update public.dg_players set score = score + gp, correct_count = correct_count + 1,
           total_guess_ms = total_guess_ms + ms,
           best_guess_ms = least(coalesce(best_guess_ms, ms), ms)
     where id = p_guesser;
    update public.dg_players set score = score + dp, drawings_guessed = drawings_guessed + 1
     where id = r.drawer_id;
  end if;
  res := jsonb_build_object('guessed', p_guesser is not null, 'word', s.word,
           'guesser_id', p_guesser, 'guesser_points', gp,
           'drawer_id', r.drawer_id, 'drawer_points', dp, 'ms', ms);
  update public.dg_rooms set status = 'round_end', last_word = s.word, last_result = res,
         ends_at = null, next_at = now() + interval '6 seconds', updated_at = now()
   where id = p_room;
  if p_guesser is null then
    insert into public.dg_messages(room_id, kind, body, round_no)
      values (p_room, 'system', 'انتهى الوقت ⏰ الكلمة كانت: ' || s.word, r.round_no);
  else
    insert into public.dg_messages(room_id, kind, body, round_no)
      values (p_room, 'system', 'الكلمة كانت: ' || s.word, r.round_no);
  end if;
  update public.dg_room_secrets set word = null where room_id = p_room;
  return res;
end $$;

-- ---------------------------------------------------------------- public RPCs
create or replace function public.dg_create_room(p_name text, p_rounds int, p_seconds int, p_category text)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare v_code text; v_room uuid; v_player uuid; v_token text;
        alphabet text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; i int;
begin
  p_name := left(trim(coalesce(p_name, '')), 20);
  if p_name = '' then raise exception 'name_required'; end if;
  if p_rounds not in (5, 10, 15) then p_rounds := 5; end if;
  p_seconds := greatest(30, least(180, coalesce(p_seconds, 90)));
  if p_category is null or (p_category <> 'all' and not exists
      (select 1 from public.dg_words where category = p_category)) then
    p_category := 'all';
  end if;
  delete from public.dg_rooms where updated_at < now() - interval '2 days';
  loop
    v_code := '';
    for i in 1..5 loop
      v_code := v_code || substr(alphabet, 1 + floor(random() * length(alphabet))::int, 1);
    end loop;
    exit when not exists (select 1 from public.dg_rooms where code = v_code);
  end loop;
  insert into public.dg_rooms(code, total_rounds, round_seconds, category)
    values (v_code, p_rounds, p_seconds, p_category) returning id into v_room;
  insert into public.dg_room_secrets(room_id) values (v_room);
  insert into public.dg_players(room_id, name, seat) values (v_room, p_name, 1) returning id into v_player;
  v_token := replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '');
  insert into public.dg_player_secrets values (v_player, v_token);
  update public.dg_rooms set host_id = v_player where id = v_room;
  insert into public.dg_messages(room_id, kind, body) values (v_room, 'system', p_name || ' أنشأ الغرفة 🎨');
  return jsonb_build_object('code', v_code, 'player_id', v_player, 'token', v_token);
end $$;

create or replace function public.dg_join_room(p_code text, p_name text)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare r public.dg_rooms; v_player uuid; v_token text; v_seat int; n int;
begin
  p_name := left(trim(coalesce(p_name, '')), 20);
  if p_name = '' then raise exception 'name_required'; end if;
  select * into r from public.dg_rooms where code = upper(trim(p_code)) for update;
  if not found then raise exception 'room_not_found'; end if;
  select count(*) into n from public.dg_players where room_id = r.id;
  if n >= 2 then raise exception 'room_full'; end if;
  select coalesce(min(s), 1) into v_seat from generate_series(1, 2) s
    where s not in (select seat from public.dg_players where room_id = r.id);
  insert into public.dg_players(room_id, name, seat) values (r.id, p_name, v_seat) returning id into v_player;
  v_token := replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '');
  insert into public.dg_player_secrets values (v_player, v_token);
  if r.host_id is null then update public.dg_rooms set host_id = v_player where id = r.id; end if;
  update public.dg_rooms set updated_at = now() where id = r.id;
  insert into public.dg_messages(room_id, kind, body) values (r.id, 'system', p_name || ' انضم إلى الغرفة 👋');
  return jsonb_build_object('code', r.code, 'player_id', v_player, 'token', v_token);
end $$;

create or replace function public.dg_rejoin(p_code text, p_token text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.dg_players;
begin
  p := public.dg_auth(p_code, p_token);
  return jsonb_build_object('player_id', p.id, 'room_id', p.room_id);
end $$;

create or replace function public.dg_update_settings(p_code text, p_token text, p_rounds int, p_seconds int, p_category text)
returns void
language plpgsql security definer set search_path = public as $$
declare p public.dg_players; r public.dg_rooms;
begin
  p := public.dg_auth(p_code, p_token);
  select * into r from public.dg_rooms where id = p.room_id for update;
  if r.status not in ('lobby', 'finished') then raise exception 'game_running'; end if;
  if p_rounds not in (5, 10, 15) then p_rounds := r.total_rounds; end if;
  p_seconds := greatest(30, least(180, coalesce(p_seconds, r.round_seconds)));
  if p_category is null or (p_category <> 'all' and not exists
      (select 1 from public.dg_words where category = p_category)) then
    p_category := r.category;
  end if;
  update public.dg_rooms set total_rounds = p_rounds, round_seconds = p_seconds,
         category = p_category, updated_at = now() where id = r.id;
end $$;

create or replace function public.dg_start_game(p_code text, p_token text) returns void
language plpgsql security definer set search_path = public as $$
declare p public.dg_players; r public.dg_rooms; n int;
begin
  p := public.dg_auth(p_code, p_token);
  select * into r from public.dg_rooms where id = p.room_id for update;
  if r.status not in ('lobby', 'finished') then raise exception 'game_running'; end if;
  select count(*) into n from public.dg_players where room_id = r.id;
  if n < 2 then raise exception 'need_two_players'; end if;
  update public.dg_players set score = 0, correct_count = 0, drawings_guessed = 0, rounds_drawn = 0,
         total_guess_ms = 0, best_guess_ms = null, guesses_made = 0 where room_id = r.id;
  update public.dg_rooms set round_no = 0, last_word = null, last_result = null where id = r.id;
  insert into public.dg_messages(room_id, kind, body) values (r.id, 'system', 'بدأت المباراة! 🚀');
  perform public.dg_next_round(r.id);
end $$;

-- advances the server-side clock; safe to call any time by either player
create or replace function public.dg_tick(p_code text, p_token text) returns text
language plpgsql security definer set search_path = public as $$
declare p public.dg_players; r public.dg_rooms;
begin
  p := public.dg_auth(p_code, p_token);
  select * into r from public.dg_rooms where id = p.room_id for update;
  if r.status = 'drawing' and now() >= r.ends_at then
    perform public.dg_end_round(r.id, null);
    return 'round_end';
  elsif r.status = 'round_end' and now() >= r.next_at then
    perform public.dg_next_round(r.id);
    return 'next';
  end if;
  return r.status;
end $$;

create or replace function public.dg_get_word(p_code text, p_token text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.dg_players; r public.dg_rooms; s public.dg_room_secrets;
begin
  p := public.dg_auth(p_code, p_token);
  select * into r from public.dg_rooms where id = p.room_id;
  if r.status <> 'drawing' or r.drawer_id <> p.id then return null; end if;
  select * into s from public.dg_room_secrets where room_id = r.id;
  return jsonb_build_object('word', s.word, 'round_no', r.round_no,
                            'can_change', r.word_changes < 1);
end $$;

create or replace function public.dg_change_word(p_code text, p_token text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.dg_players; r public.dg_rooms;
begin
  p := public.dg_auth(p_code, p_token);
  select * into r from public.dg_rooms where id = p.room_id for update;
  if r.status <> 'drawing' or r.drawer_id <> p.id then raise exception 'not_drawer'; end if;
  if r.word_changes >= 1 then raise exception 'no_changes_left'; end if;
  perform public.dg_pick_word(r.id);
  update public.dg_rooms set word_changes = word_changes + 1, updated_at = now() where id = r.id;
  insert into public.dg_messages(room_id, kind, body, round_no)
    values (r.id, 'system', p.name || ' غيّر الكلمة 🔄', r.round_no);
  return public.dg_get_word(p_code, p_token);
end $$;

-- the ONLY place a guess is judged — the word never leaves the server
create or replace function public.dg_send(p_code text, p_token text, p_text text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare p public.dg_players; r public.dg_rooms; s public.dg_room_secrets;
        g text; w text; d int; tol int; last_at timestamptz; res jsonb;
begin
  p := public.dg_auth(p_code, p_token);
  p_text := left(trim(coalesce(p_text, '')), 80);
  if p_text = '' then return jsonb_build_object('result', 'empty'); end if;

  select max(created_at) into last_at from public.dg_messages where player_id = p.id;
  if last_at is not null and now() - last_at < interval '400 milliseconds' then
    return jsonb_build_object('result', 'slow_down');
  end if;

  select * into r from public.dg_rooms where id = p.room_id for update;
  select * into s from public.dg_room_secrets where room_id = r.id;

  -- not a live guessing moment => plain chat (but never let the drawer leak the word)
  if r.status <> 'drawing' or r.drawer_id = p.id then
    if r.status = 'drawing' and s.word is not null then
      g := public.dg_norm(p_text); w := public.dg_norm(s.word);
      if position(w in replace(g, ' ', '')) > 0 or position(w in g) > 0
         or levenshtein(g, w) <= 1 then
        return jsonb_build_object('result', 'blocked');
      end if;
    end if;
    insert into public.dg_messages(room_id, player_id, kind, body, round_no)
      values (r.id, p.id, 'chat', p_text, r.round_no);
    return jsonb_build_object('result', 'chat');
  end if;

  if now() >= r.ends_at then
    perform public.dg_end_round(r.id, null);
    return jsonb_build_object('result', 'late');
  end if;

  update public.dg_players set guesses_made = guesses_made + 1 where id = p.id;
  g := public.dg_norm(p_text);
  w := public.dg_norm(s.word);

  if g = w or replace(g, ' ', '') = replace(w, ' ', '')
     or (' ' || g || ' ') like ('% ' || w || ' %') then
    insert into public.dg_messages(room_id, player_id, kind, body, round_no)
      values (r.id, p.id, 'correct', '', r.round_no);
    res := public.dg_end_round(r.id, p.id);
    return jsonb_build_object('result', 'correct', 'points', res->'guesser_points');
  end if;

  d := levenshtein(g, w);
  tol := case when char_length(w) <= 3 then 1 when char_length(w) <= 6 then 1 else 2 end;
  if d <= tol or (char_length(g) >= 3 and position(g in w) > 0)
     or (char_length(w) >= 3 and position(w in g) > 0) then
    insert into public.dg_messages(room_id, player_id, kind, body, round_no)
      values (r.id, p.id, 'close', p_text, r.round_no);
    return jsonb_build_object('result', 'close');
  end if;

  insert into public.dg_messages(room_id, player_id, kind, body, round_no)
    values (r.id, p.id, 'guess', p_text, r.round_no);
  return jsonb_build_object('result', 'wrong');
end $$;

create or replace function public.dg_leave(p_code text, p_token text) returns void
language plpgsql security definer set search_path = public as $$
declare p public.dg_players; r public.dg_rooms; other uuid;
begin
  p := public.dg_auth(p_code, p_token);
  select * into r from public.dg_rooms where id = p.room_id for update;
  delete from public.dg_players where id = p.id;
  select id into other from public.dg_players where room_id = r.id limit 1;
  if other is null then
    delete from public.dg_rooms where id = r.id;
    return;
  end if;
  update public.dg_rooms set host_id = other,
         status = case when status in ('drawing','round_end') then 'lobby' else status end,
         drawer_id = null, ends_at = null, next_at = null, word_hint = null, updated_at = now()
   where id = r.id;
  update public.dg_room_secrets set word = null where room_id = r.id;
  insert into public.dg_messages(room_id, kind, body) values (r.id, 'system', p.name || ' غادر الغرفة 🚪');
end $$;

-- lock down internals, expose only the public RPCs
revoke execute on function
  public.dg_norm(text), public.dg_hint(text), public.dg_auth(text, text),
  public.dg_pick_word(uuid), public.dg_next_round(uuid), public.dg_end_round(uuid, uuid),
  public.dg_create_room(text, int, int, text), public.dg_join_room(text, text),
  public.dg_rejoin(text, text), public.dg_update_settings(text, text, int, int, text),
  public.dg_start_game(text, text), public.dg_tick(text, text), public.dg_get_word(text, text),
  public.dg_change_word(text, text), public.dg_send(text, text, text), public.dg_leave(text, text)
from public, anon, authenticated;
grant execute on function
  public.dg_create_room(text, int, int, text),
  public.dg_join_room(text, text),
  public.dg_rejoin(text, text),
  public.dg_update_settings(text, text, int, int, text),
  public.dg_start_game(text, text),
  public.dg_tick(text, text),
  public.dg_get_word(text, text),
  public.dg_change_word(text, text),
  public.dg_send(text, text, text),
  public.dg_leave(text, text)
to anon, authenticated;

-- ---------------------------------------------------------------- words
insert into public.dg_words(word, category) values
  ('قطة', 'easy'),
  ('كلب', 'easy'),
  ('شمس', 'easy'),
  ('قمر', 'easy'),
  ('بيت', 'easy'),
  ('شجرة', 'easy'),
  ('سيارة', 'easy'),
  ('كرة', 'easy'),
  ('تفاحة', 'easy'),
  ('موزة', 'easy'),
  ('سمكة', 'easy'),
  ('نجمة', 'easy'),
  ('وردة', 'easy'),
  ('كتاب', 'easy'),
  ('قلم', 'easy'),
  ('باب', 'easy'),
  ('نافذة', 'easy'),
  ('ساعة', 'easy'),
  ('كرسي', 'easy'),
  ('طاولة', 'easy'),
  ('عين', 'easy'),
  ('يد', 'easy'),
  ('قلب', 'easy'),
  ('مظلة', 'easy'),
  ('بالون', 'easy'),
  ('كعكة', 'easy'),
  ('بيضة', 'easy'),
  ('جبل', 'easy'),
  ('بحر', 'easy'),
  ('غيمة', 'easy'),
  ('مطر', 'easy'),
  ('ثلج', 'easy'),
  ('نار', 'easy'),
  ('مفتاح', 'easy'),
  ('هاتف', 'easy'),
  ('حذاء', 'easy'),
  ('قبعة', 'easy'),
  ('نظارة', 'easy'),
  ('سرير', 'easy'),
  ('فراشة', 'easy'),
  ('بطيخ', 'easy'),
  ('جزرة', 'easy'),
  ('حليب', 'easy'),
  ('خبز', 'easy'),
  ('طائرة', 'medium'),
  ('قطار', 'medium'),
  ('دراجة', 'medium'),
  ('سفينة', 'medium'),
  ('صاروخ', 'medium'),
  ('جسر', 'medium'),
  ('برج', 'medium'),
  ('خيمة', 'medium'),
  ('مصباح', 'medium'),
  ('كاميرا', 'medium'),
  ('تلفاز', 'medium'),
  ('حاسوب', 'medium'),
  ('قيثارة', 'medium'),
  ('طبل', 'medium'),
  ('مقص', 'medium'),
  ('مطرقة', 'medium'),
  ('فرشاة أسنان', 'medium'),
  ('ثلاجة', 'medium'),
  ('غسالة', 'medium'),
  ('مروحة', 'medium'),
  ('سلم', 'medium'),
  ('حديقة', 'medium'),
  ('مدرسة', 'medium'),
  ('مستشفى', 'medium'),
  ('شاطئ', 'medium'),
  ('صحراء', 'medium'),
  ('بركان', 'medium'),
  ('قوس قزح', 'medium'),
  ('إشارة مرور', 'medium'),
  ('عجلة', 'medium'),
  ('بوصلة', 'medium'),
  ('خريطة', 'medium'),
  ('كنز', 'medium'),
  ('تاج', 'medium'),
  ('سيف', 'medium'),
  ('درع', 'medium'),
  ('قلعة', 'medium'),
  ('منارة', 'medium'),
  ('ساعة رملية', 'medium'),
  ('مغناطيس', 'medium'),
  ('مسبح', 'medium'),
  ('ملعب', 'medium'),
  ('مخيم', 'medium'),
  ('حافلة', 'medium'),
  ('حرية', 'hard'),
  ('صداقة', 'hard'),
  ('وقت', 'hard'),
  ('أحلام', 'hard'),
  ('جاذبية', 'hard'),
  ('صدى', 'hard'),
  ('ظل', 'hard'),
  ('انعكاس', 'hard'),
  ('كهرباء', 'hard'),
  ('إنترنت', 'hard'),
  ('ذاكرة', 'hard'),
  ('حنين', 'hard'),
  ('كسوف', 'hard'),
  ('زلزال', 'hard'),
  ('سراب', 'hard'),
  ('هجرة', 'hard'),
  ('توازن', 'hard'),
  ('شبكة عنكبوت', 'hard'),
  ('ناطحة سحاب', 'hard'),
  ('غواصة', 'hard'),
  ('تلسكوب', 'hard'),
  ('مجهر', 'hard'),
  ('أهرامات', 'hard'),
  ('رادار', 'hard'),
  ('حمض نووي', 'hard'),
  ('ثقب أسود', 'hard'),
  ('مجرة', 'hard'),
  ('عاصفة رملية', 'hard'),
  ('ألعاب نارية', 'hard'),
  ('منطاد', 'hard'),
  ('روبوت', 'hard'),
  ('مصعد', 'hard'),
  ('سلم متحرك', 'hard'),
  ('بطارية', 'hard'),
  ('قمر صناعي', 'hard'),
  ('أخطبوط', 'hard'),
  ('شلال', 'hard'),
  ('إعصار', 'hard'),
  ('كابوس', 'hard'),
  ('فوضى', 'hard'),
  ('سلام', 'hard'),
  ('دجاجة ترقص', 'funny'),
  ('قطة بنظارة', 'funny'),
  ('بطريق يتزلج', 'funny'),
  ('فيل في مصعد', 'funny'),
  ('زرافة بربطة عنق', 'funny'),
  ('سمكة تطير', 'funny'),
  ('بقرة على دراجة', 'funny'),
  ('موظف نائم', 'funny'),
  ('شخير', 'funny'),
  ('عطسة', 'funny'),
  ('كرش', 'funny'),
  ('صلعة', 'funny'),
  ('شنب طويل', 'funny'),
  ('جدة على سكيت', 'funny'),
  ('قرد يأكل موزة', 'funny'),
  ('بيتزا بالأناناس', 'funny'),
  ('ضفدع بتاج', 'funny'),
  ('ديناصور يشرب شاي', 'funny'),
  ('خروف بنظارة شمسية', 'funny'),
  ('كلب يقرأ جريدة', 'funny'),
  ('بطة في حوض استحمام', 'funny'),
  ('سلحفاة مستعجلة', 'funny'),
  ('أسد خائف من فأر', 'funny'),
  ('فطور محروق', 'funny'),
  ('قطة على الكيبورد', 'funny'),
  ('حذاء مثقوب', 'funny'),
  ('رجل ثلج يذوب', 'funny'),
  ('شبح لطيف', 'funny'),
  ('كائن فضائي يتسوق', 'funny'),
  ('شعر منكوش', 'funny'),
  ('بطة بحذاء', 'funny'),
  ('عريس هربان', 'funny'),
  ('نملة ترفع فيل', 'funny'),
  ('سمكة في كوب شاي', 'funny'),
  ('فأر في المطبخ', 'funny'),
  ('أسد', 'things_animals'),
  ('نمر', 'things_animals'),
  ('فيل', 'things_animals'),
  ('زرافة', 'things_animals'),
  ('قرد', 'things_animals'),
  ('حصان', 'things_animals'),
  ('جمل', 'things_animals'),
  ('أرنب', 'things_animals'),
  ('دب', 'things_animals'),
  ('ثعلب', 'things_animals'),
  ('ذئب', 'things_animals'),
  ('بطريق', 'things_animals'),
  ('دلفين', 'things_animals'),
  ('حوت', 'things_animals'),
  ('قرش', 'things_animals'),
  ('تمساح', 'things_animals'),
  ('سلحفاة', 'things_animals'),
  ('ضفدع', 'things_animals'),
  ('أفعى', 'things_animals'),
  ('نحلة', 'things_animals'),
  ('نملة', 'things_animals'),
  ('عنكبوت', 'things_animals'),
  ('بومة', 'things_animals'),
  ('نسر', 'things_animals'),
  ('ببغاء', 'things_animals'),
  ('طاووس', 'things_animals'),
  ('خفاش', 'things_animals'),
  ('كنغر', 'things_animals'),
  ('باندا', 'things_animals'),
  ('فأر', 'things_animals'),
  ('مخدة', 'things_animals'),
  ('ملعقة', 'things_animals'),
  ('شوكة', 'things_animals'),
  ('كوب', 'things_animals'),
  ('إبريق', 'things_animals'),
  ('سجادة', 'things_animals'),
  ('مرآة', 'things_animals'),
  ('مشط', 'things_animals'),
  ('حقيبة', 'things_animals'),
  ('محفظة', 'things_animals'),
  ('دجاجة', 'things_animals'),
  ('بقرة', 'things_animals'),
  ('خروف', 'things_animals'),
  ('حلزون', 'things_animals'),
  ('سوبرمان', 'movies'),
  ('باتمان', 'movies'),
  ('سبايدرمان', 'movies'),
  ('هاري بوتر', 'movies'),
  ('شرلوك هولمز', 'movies'),
  ('علاء الدين', 'movies'),
  ('سندريلا', 'movies'),
  ('بياض الثلج', 'movies'),
  ('الأسد الملك', 'movies'),
  ('تيتانيك', 'movies'),
  ('دراكولا', 'movies'),
  ('فرانكنشتاين', 'movies'),
  ('روبن هود', 'movies'),
  ('طرزان', 'movies'),
  ('بينوكيو', 'movies'),
  ('ميكي ماوس', 'movies'),
  ('توم وجيري', 'movies'),
  ('شريك', 'movies'),
  ('نيمو', 'movies'),
  ('جوكر', 'movies'),
  ('الرجل الحديدي', 'movies'),
  ('هالك', 'movies'),
  ('المرأة الخارقة', 'movies'),
  ('ليلى والذئب', 'movies'),
  ('سندباد', 'movies'),
  ('علي بابا', 'movies'),
  ('جيمس بوند', 'movies'),
  ('زورو', 'movies'),
  ('القرصان', 'movies'),
  ('المحقق كونان', 'movies'),
  ('بيكاتشو', 'movies'),
  ('باربي', 'movies'),
  ('كابتن ماجد', 'movies'),
  ('عدنان ولينا', 'movies'),
  ('السنافر', 'movies'),
  ('مصاص دماء', 'movies'),
  ('الساحر', 'movies'),
  ('الأميرة', 'movies'),
  ('الفضائي', 'movies'),
  ('المومياء', 'movies'),
  ('الزومبي', 'movies'),
  ('يسبح', 'actions'),
  ('يركض', 'actions'),
  ('ينام', 'actions'),
  ('يأكل', 'actions'),
  ('يطبخ', 'actions'),
  ('يرقص', 'actions'),
  ('يغني', 'actions'),
  ('يضحك', 'actions'),
  ('يبكي', 'actions'),
  ('يقفز', 'actions'),
  ('يتسلق', 'actions'),
  ('يصطاد', 'actions'),
  ('يقود سيارة', 'actions'),
  ('يقرأ', 'actions'),
  ('يكتب', 'actions'),
  ('يرسم', 'actions'),
  ('يصفق', 'actions'),
  ('يتثاءب', 'actions'),
  ('يعطس', 'actions'),
  ('يحلق ذقنه', 'actions'),
  ('يغسل الصحون', 'actions'),
  ('يكوي الملابس', 'actions'),
  ('يلعب كرة', 'actions'),
  ('يتزلج', 'actions'),
  ('يصور سيلفي', 'actions'),
  ('ينتظر الباص', 'actions'),
  ('يتسوق', 'actions'),
  ('يزرع شجرة', 'actions'),
  ('يصلح سيارة', 'actions'),
  ('يمشي تحت المطر', 'actions'),
  ('يتشاجر', 'actions'),
  ('يعتذر', 'actions'),
  ('يتصل بالهاتف', 'actions'),
  ('يفتح هدية', 'actions'),
  ('يشرب شاي', 'actions'),
  ('يرفع أثقال', 'actions'),
  ('يتأمل', 'actions'),
  ('يهرب من نحلة', 'actions'),
  ('يطير طائرة ورقية', 'actions'),
  ('ينفخ بالون', 'actions'),
  ('يحتفل', 'actions');

-- server clock (lets every phone show the same countdown)
create or replace function public.dg_now() returns timestamptz
language sql stable as $$ select now() $$;
grant execute on function public.dg_now() to anon, authenticated;
