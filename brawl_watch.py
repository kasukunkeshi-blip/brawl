from datetime import datetime, timedelta, timezone
import json
import os
import time
import urllib.parse
import requests

API_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiIsImtpZCI6IjI4YTMxOGY3LTAwMDAtYTFlYi03ZmExLTJjNzQzM2M2Y2NhNSJ9.eyJpc3MiOiJzdXBlcmNlbGwiLCJhdWQiOiJzdXBlcmNlbGw6Z2FtZWFwaSIsImp0aSI6IjY3ODViYjg2LTAyYWYtNDY3ZC04MjZmLWRlMGJmYTQ2ZTBmYiIsImlhdCI6MTc5NjcwNDAzNiwic3ViIjoiZGV2ZWxvcGVyL2U4ZDk4MjkzLTBiODgtNDkyMC05NGY2LWU2OWIyN2YzYWExMiIsInNjb3BlcyI6WyJicmF3bHN0YXJzIl0sImxpbWl0cyI6W3sidGllciI6ImRldmVsb3Blci9zaWx2ZXIiLCJ0eXBlIjoidGhyb3R0bGluZyJ9LHsiY2lkcnMiOlsiMTE5LjE3NC4yMjcuNjEiLCI0NS43OS4yMTguNzkiXSwidHlwZSI6ImNsaWVudCJ9XX0.aXrEeD2MvUdIEmLw4KalqjAFNDYoP3tHmVFimTA3ZifBo3cs_LLNoIkkGt9REEPkR2aL9eGDUyNzzZHqTlDNLg"
WEBHOOK_URL = "https://discord.com/api/webhooks/1579327667541639278/7ABUGVedGuAMRFor8uxYgBYEtFw9vwY7LigGl9G0a2Vn34HUtKEagNhIxH7IAE_YY9rD"
STATE_FILE = "state.json"

PLAYER_TAGS = [
    "#2VLJLQ9J2L",
    "#PQ9C02UY9",
    "#GQYPC9292",
    "#L8JC02G88",
    "#LRQ88JJ22",
    "#V88G29YGJ",
    "#GCPY98PRP",
    "#PR09UP8V9",
    "#RGQU0G8RU",
]

BRAWLER_NAMES = {
    "SHELLY": "シェリー", "NITA": "ニタ", "COLT": "コルト", "BULL": "ブル",
    "BROCK": "ブロック", "EL PRIMO": "エル・プリモ", "BARLEY": "バーリー", "POCO": "ポコ",
    "ROSA": "ローサ", "JESSIE": "ジェシー", "DYNAMIKE": "ダイナマイク", "TICK": "ティック",
    "8-BIT": "8ビット", "RICO": "リコ", "DARRYL": "ダリル", "PENNY": "ペニー",
    "CARL": "カール", "JACKY": "ジャッキー", "GUS": "ガス", "BO": "ボウ",
    "EMZ": "Emz", "STU": "ストゥー", "PIPER": "エリザベス", "PAM": "パム",
    "FRANK": "フランケン", "BIBI": "ビビ", "BEA": "ビー", "NANI": "ナーニ",
    "EDGAR": "エドガー", "GRIFF": "グリフ", "GROM": "グロム", "BONNIE": "ボニー",
    "GALE": "ゲイル", "COLETTE": "コレット", "BELLE": "ベル", "ASH": "アッシュ",
    "LOLA": "ローラ", "SAM": "サム", "MANDY": "マンディ", "MAISIE": "メイジー",
    "HANK": "ハンク", "PEARL": "パール", "LARRY & LAWRIE": "ラリー＆ローリー",
    "ANGELO": "アンジェロ", "BERRY": "ベリー", "SHADE": "シェイド", "MEEPLE": "ミープル",
    "MORTIS": "モーティス", "TARA": "タラ", "GENE": "ジーン", "MAX": "MAX",
    "MR. P": "ミスターP", "SPROUT": "スプラウト", "BYRON": "バイロン", "SQUEAK": "スクウィーク",
    "LOU": "ルー", "RUFFS": "ラフス", "BUZZ": "バズ", "FANG": "ファング",
    "EVE": "イヴ", "JANET": "ジャネット", "OTIS": "オーティス", "BUSTER": "バスター",
    "GRAY": "グレイ", "R-T": "R-T", "WILLOW": "ウィロー", "DOUG": "ダグ",
    "CHUCK": "チャック", "CHARLIE": "チャーリー", "MICO": "ミコ", "MELODIE": "メロディー",
    "LILY": "リリー", "CLANCY": "クランシー", "MOE": "モー", "JUJU": "ジュジュ",
    "OLLIE": "オーリー", "FINX": "フィンクス", "LUMI": "ルミ", "JAE-YONG": "ジェヨン",
    "KAZE": "カゼ", "ALLI": "アリ", "TRUNK": "トランク", "MINA": "ミナ",
    "ZIGGY": "ジギー", "GIGI": "ジジ",
    "PIERCE": "ピアス", "GLOWY": "グローウィー", "NAJIA": "ナジア",
    "STARR NOVA": "スターノヴァ", "THUNDER FROGS": "サンダーフロッグ",
    "SPIKE": "スパイク", "CROW": "クロウ", "LEON": "レオン", "SANDY": "サンディ",
    "AMBER": "アンバー", "MEG": "メグ", "SURGE": "サージ", "CHESTER": "チェスター",
    "CORDELIUS": "コーデリアス", "KIT": "キット", "DRACO": "ドラコ", "KENJI": "ケンジ",
}

MODE_NAMES = {
    "brawlBall": "ブロストライカー",
    "gemGrab": "エメラルドハント",
    "soloShowdown": "バトルロイヤル（ソロ）",
    "duoShowdown": "バトルロイヤル（デュオ）",
    "trioShowdown": "バトルロイヤル（トリオ）",
    "bounty": "賞金稼ぎ",
    "heist": "強奪",
    "hotZone": "ホットゾーン",
    "knockout": "ノックアウト",
    "wipeout": "殲滅",
    "duels": "デュエル",
    "siege": "制圧",
    "payload": "ペイロード",
    "botDrop": "ボットドロップ",
    "hunters": "ハンターズ",
    "holdTheTrophy": "トロフィー泥棒",
    "trophyThieves": "プレゼント泥棒",
    "snowtelThieves": "プレゼント泥棒",
    "basketBrawl": "バスケットブロスタ",
    "volleyBrawl": "バレーブロスタ",
    "paintBrawl": "ペイントブロスタ",
    "jellyfishing": "クラゲ採り",
    "trophyEscape": "トロフィーエスケープ",
    "cleaningDuty": "お掃除大作戦",
    "brawlHockey": "ブロスタホッケー",
    "bossFight": "ボスファイト",
    "roboRumble": "ロボットファイト",
    "bigGame": "ビッグゲーム",
}

JST = timezone(timedelta(hours=9))
headers = {"Authorization": f"Bearer {API_TOKEN}"}


def normalize_tag(t: str) -> str:
    return t.lstrip("#").upper()


def format_jst_time(battle_time: str) -> str:
    if not battle_time:
        return "時刻不明"
    try:
        clean_str = battle_time.split(".")[0].rstrip("Z")
        dt_utc = datetime.strptime(clean_str, "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
        dt_jst = dt_utc.astimezone(JST)
        return dt_jst.strftime("%m/%d %H:%M")
    except Exception:
        return battle_time


def load_state() -> dict:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {}


def save_state(state: dict) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def send_discord(message: str) -> None:
    for attempt in range(4):
        resp = requests.post(WEBHOOK_URL, json={"content": message}, timeout=10)
        if resp.status_code == 429:
            retry_after = 2.0
            try:
                retry_after = float(resp.json().get("retry_after", 2.0))
            except Exception:
                pass
            time.sleep(min(max(retry_after, 1.0), 10.0))
            continue
        resp.raise_for_status()
        time.sleep(1.5)
        return
    resp.raise_for_status()


def get_player_name(encoded_tag: str, fallback: str) -> str:
    try:
        r = requests.get(f"https://bsproxy.royaleapi.dev/v1/players/{encoded_tag}", headers=headers, timeout=10)
        if r.status_code == 200:
            name = r.json().get("name")
            if name:
                return name
    except Exception:
        pass
    return fallback


def resolve_brawler_name(raw_name):
    if not raw_name:
        return "不明"
    return BRAWLER_NAMES.get(raw_name.strip().upper(), raw_name)


def find_player_info(battle_item: dict, target_tag: str):
    clean_target = normalize_tag(target_tag)
    log_name = target_tag
    brawler_name = "不明"
    found_rank = None

    battle = battle_item.get("battle", {})
    groups = battle.get("teams")
    if groups:
        for team in groups:
            for p in team:
                if normalize_tag(p.get("tag", "")) == clean_target:
                    log_name = p.get("name", target_tag)
                    b = p.get("brawler", {})
                    brawler_name = resolve_brawler_name(b.get("name"))
                    return log_name, brawler_name, found_rank

    players = battle.get("players", [])
    for p in players:
        if normalize_tag(p.get("tag", "")) == clean_target:
            log_name = p.get("name", target_tag)
            brawlers_list = p.get("brawlers")
            if brawlers_list and isinstance(brawlers_list, list):
                names = [resolve_brawler_name(x.get("name")) for x in brawlers_list if x.get("name")]
                if names:
                    brawler_name = " / ".join(names)
            else:
                b = p.get("brawler", {})
                brawler_name = resolve_brawler_name(b.get("name"))
            if p.get("rank") is not None:
                found_rank = p.get("rank")
            return log_name, brawler_name, found_rank

    return log_name, brawler_name, found_rank


def format_result(battle: dict, found_rank):
    raw_result = battle.get("result")
    if raw_result:
        result_map = {
            "victory": "🏆 勝利",
            "defeat": "💀 敗北",
            "draw": "🤝 引き分け",
        }
        return result_map.get(raw_result.lower(), raw_result)
    rank = battle.get("rank") if battle.get("rank") is not None else found_rank
    if rank is not None:
        return f"🏅 {rank}位"
    return "結果不明"


def format_mode_with_ranked(battle: dict) -> str:
    raw_mode = battle.get("mode", "不明なモード")
    mode = MODE_NAMES.get(raw_mode, raw_mode)
    battle_type = (battle.get("type") or "").lower()
    if battle_type == "soloranked":
        return f"{mode}（ガチバトル）"
    return mode


def get_map_name(battle_item: dict) -> str:
    event = battle_item.get("event") or {}
    map_name = event.get("map")
    return map_name if map_name else "不明"


def main():
    state = load_state()
    updated = False
    pending_notifications = []

    for tag in PLAYER_TAGS:
        try:
            encoded_tag = urllib.parse.quote(tag)
            url = f"https://bsproxy.royaleapi.dev/v1/players/{encoded_tag}/battlelog"
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                items = response.json().get("items", [])
                if not items:
                    continue

                latest_time = items[0]["battleTime"]
                prev_time = state.get(tag)

                if prev_time is None:
                    state[tag] = latest_time
                    updated = True
                    save_state(state)
                    disp = get_player_name(encoded_tag, tag)
                    print(f"[{disp} ({tag})] 初回データ記録完了: {latest_time}")

                elif latest_time > prev_time:
                    new_items = []
                    for item in items:
                        bt = item.get("battleTime")
                        if not bt or bt <= prev_time:
                            break
                        new_items.append(item)

                    if new_items:
                        player_name = get_player_name(encoded_tag, find_player_info(new_items[0], tag)[0])
                        for item in new_items:
                            bt = item.get("battleTime", latest_time)
                            battle = item.get("battle", {})
                            mode_label = format_mode_with_ranked(battle)
                            map_name = get_map_name(item)
                            _, brawler_name, found_rank = find_player_info(item, tag)
                            result_text = format_result(battle, found_rank)

                            pending_notifications.append({
                                "battle_time": bt,
                                "jst_time": format_jst_time(bt),
                                "player_name": player_name,
                                "tag": tag,
                                "result_text": result_text,
                                "mode_label": mode_label,
                                "map_name": map_name,
                                "brawler_name": brawler_name,
                            })
            else:
                print(f"[{tag}] エラー発生: ステータスコード {response.status_code}")

        except Exception as e:
            print(f"[{tag}] 通信エラー: {e}")

    pending_notifications.sort(key=lambda x: x["battle_time"])

    for n in pending_notifications:
        send_discord(
            f"🚨 **{n['player_name']}**（`{n['tag']}`）の試合終了！\n"
            f"結果: **{n['result_text']}** ／ モード: **{n['mode_label']}** ／ マップ: **{n['map_name']}** ／ キャラ: **{n['brawler_name']}** ／ 時刻: **{n['jst_time']}**"
        )
        print(
            f"[{n['player_name']}] 通知送信: {n['result_text']} / {n['mode_label']} / {n['map_name']} / "
            f"{n['brawler_name']} / {n['jst_time']} ({n['battle_time']})"
        )
        tag = n["tag"]
        if n["battle_time"] > state.get(tag, ""):
            state[tag] = n["battle_time"]
            updated = True
            save_state(state)

    if updated:
        save_state(state)


if __name__ == "__main__":
    main()
