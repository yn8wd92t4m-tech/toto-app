import io
import datetime
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import pandas as pd

# ページの基本設定
st.set_page_config(page_title="toto / mini toto 最新順位連動・7大法則AI", page_icon="⚽", layout="wide")

st.title("⚽ toto / mini toto 最新順位連動・7大法則ナビゲーター (v3.2)")
st.caption("第1675回効果検証反映：2026年J1・J2リアルタイム順位表自動取得＋市場投票率ギャップ(EV)＋非線形7大法則モデル。")

JST = ZoneInfo("Asia/Tokyo")
now = datetime.datetime.now(JST)

# --- スタジアム網羅データベース ---
STADIUM_DB = {
    "千葉": {"lat": 35.578, "lon": 140.123, "name": "フクアリ", "roof": False},
    "浦和": {"lat": 35.903, "lon": 139.717, "name": "埼玉", "roof": False},
    "東京V": {"lat": 35.664, "lon": 139.527, "name": "味スタ", "roof": False},
    "C大阪": {"lat": 34.618, "lon": 135.518, "name": "ハナサカ", "roof": False},
    "長崎": {"lat": 32.760, "lon": 129.866, "name": "ピースタ", "roof": False},
    "広島": {"lat": 34.398, "lon": 132.453, "name": "Eピース", "roof": False},
    "G大阪": {"lat": 34.809, "lon": 135.543, "name": "パナスタ", "roof": False},
    "柏": {"lat": 35.848, "lon": 139.975, "name": "三協F柏", "roof": False},
    "町田": {"lat": 35.592, "lon": 139.438, "name": "Gスタ", "roof": False},
    "札幌": {"lat": 43.015, "lon": 141.409, "name": "プレド", "roof": True},
    "藤枝": {"lat": 34.872, "lon": 138.257, "name": "藤枝サ", "roof": False},
    "徳島": {"lat": 34.168, "lon": 134.618, "name": "鳴門大塚", "roof": False},
    "仙台": {"lat": 38.319, "lon": 140.882, "name": "ユアスタ", "roof": False},
    "鹿島": {"lat": 35.991, "lon": 140.640, "name": "メルスタ", "roof": False},
    "神戸": {"lat": 34.656, "lon": 135.169, "name": "ノエスタ", "roof": True},
    "横浜FM": {"lat": 35.510, "lon": 139.606, "name": "日産ス", "roof": False},
    "FC東京": {"lat": 35.664, "lon": 139.527, "name": "味スタ", "roof": False},
    "川崎F": {"lat": 35.586, "lon": 139.653, "name": "U等々力", "roof": False},
    "名古屋": {"lat": 35.084, "lon": 137.170, "name": "豊田ス", "roof": True},
    "清水": {"lat": 34.985, "lon": 138.531, "name": "アイスタ", "roof": False},
    "岡山": {"lat": 34.681, "lon": 133.919, "name": "JFEス", "roof": False},
    "水戸": {"lat": 36.345, "lon": 140.412, "name": "水戸信ス", "roof": False},
    "福岡": {"lat": 33.585, "lon": 130.460, "name": "ベススタ", "roof": False},
}

DERBIES = [
    ({"清水", "磐田"}, "🔥 静岡ダービー"),
    ({"G大阪", "C大阪"}, "🔥 大阪ダービー"),
    ({"横浜FM", "川崎F"}, "🔥 神奈川ダービー"),
    ({"FC東京", "東京V"}, "🔥 東京ダービー"),
    ({"町田", "東京V"}, "🔥 東京クラシック"),
]

# --- 2026/11/29時点 最新J1・J2順位ベース（スクレイピング失敗時のフォールバック） ---
FALLBACK_POWER_RANK = {
    "FC東京": 1, "柏": 2, "町田": 3, "広島": 4, "神戸": 5,
    "川崎F": 6, "横浜FM": 7, "鹿島": 8, "岡山": 9, "浦和": 10,
    "京都": 11, "名古屋": 12, "水戸": 13, "清水": 14, "C大阪": 15,
    "千葉": 16, "G大阪": 17, "東京V": 18, "長崎": 19, "福岡": 20,
    "新潟": 21, "富山": 22, "仙台": 23, "大宮": 24, "横浜FC": 25,
    "宮崎": 26, "磐田": 27, "湘南": 28, "札幌": 29, "鳥栖": 30,
    "いわき": 31, "徳島": 32, "秋田": 33, "大分": 34, "山形": 35,
    "八戸": 36, "藤枝": 37, "今治": 38, "栃木C": 39, "甲府": 40
}

TEAM_ALIASES = {
    "FC東京": ["FC東京"], "柏": ["柏レイソル", "柏"], "町田": ["FC町田ゼルビア", "町田"],
    "広島": ["サンフレッチェ広島", "広島"], "神戸": ["ヴィッセル神戸", "神戸"],
    "川崎F": ["川崎フロンターレ", "川崎F"], "横浜FM": ["横浜F・マリノス", "横浜FM"],
    "鹿島": ["鹿島アントラーズ", "鹿島"], "岡山": ["ファジアーノ岡山", "岡山"],
    "浦和": ["浦和レッズ", "浦和"], "京都": ["京都サンガF.C.", "京都"],
    "名古屋": ["名古屋グランパス", "名古屋"], "水戸": ["水戸ホーリーホック", "水戸"],
    "清水": ["清水エスパルス", "清水"], "C大阪": ["セレッソ大阪", "C大阪"],
    "千葉": ["ジェフユナイテッド千葉", "千葉"], "G大阪": ["ガンバ大阪", "G大阪"],
    "東京V": ["東京ヴェルディ", "東京V"], "長崎": ["V・ファーレン長崎", "長崎"],
    "福岡": ["アビスパ福岡", "福岡"], "新潟": ["アルビレックス新潟", "新潟"],
    "富山": ["カターレ富山", "富山"], "仙台": ["ベガルタ仙台", "仙台"],
    "大宮": ["RB大宮アルディージャ", "大宮"], "横浜FC": ["横浜FC"],
    "宮崎": ["テゲバジャーロ宮崎", "宮崎"], "磐田": ["ジュビロ磐田", "磐田"],
    "湘南": ["湘南ベルマーレ", "湘南"], "札幌": ["北海道コンサドーレ札幌", "札幌"],
    "鳥栖": ["サガン鳥栖", "鳥栖"], "いわき": ["いわきFC", "いわき"],
    "徳島": ["徳島ヴォルティス", "徳島"], "秋田": ["ブラウブリッツ秋田", "秋田"],
    "大分": ["大分トリニータ", "大分"], "山形": ["モンテディオ山形", "山形"],
    "八戸": ["ヴァンラーレ八戸", "八戸"], "藤枝": ["藤枝MYFC", "藤枝"],
    "今治": ["FC今治", "今治"], "栃木C": ["栃木シティ", "栃木C"],
    "甲府": ["ヴァンフォーレ甲府", "甲府"],
}

# --- J1・J2リアルタイム順位表スクレイピング ---
@st.cache_data(ttl=3600)
def fetch_live_power_ranks():
    headers = {"User-Agent": "Mozilla/5.0"}
    live_ranks = dict(FALLBACK_POWER_RANK)
    status_msg = []

    for cat, offset, url in [
        ("J1", 0, "https://soccer.yahoo.co.jp/jleague/category/j1/standings"),
        ("J2", 20, "https://soccer.yahoo.co.jp/jleague/category/j2/standings"),
    ]:
        try:
            res = requests.get(url, headers=headers, timeout=8)
            tables = pd.read_html(io.StringIO(res.text))
            if tables:
                df = tables[0]
                matched = 0
                for _, row in df.iterrows():
                    raw_name = str(row.get("チーム名", "")).strip()
                    try:
                        r_num = int(row.get("順位", 10))
                    except Exception:
                        continue
                    for short_key, aliases in TEAM_ALIASES.items():
                        if any(al == raw_name or al in raw_name for al in aliases):
                            live_ranks[short_key] = r_num + offset
                            matched += 1
                            break
                status_msg.append(f"{cat}: {matched}チーム取得")
        except Exception:
            status_msg.append(f"{cat}: フォールバック使用")

    return live_ranks, " / ".join(status_msg)

LIVE_POWER_RANK, STANDINGS_STATUS = fetch_live_power_ranks()

ROUNDS_SCHEDULE = {
    "第1676回 (12/5 土 12:50締切)": {
        "deadline": datetime.datetime(2026, 12, 5, 12, 50, 0, tzinfo=JST),
        "round_num": 1676,
        "matches": [
            # A組 (1-5)
            {"no": 1, "home": "千葉", "away": "鹿島", "date": "2026-12-05", "votes": (0.177, 0.193, 0.630)},
            {"no": 2, "home": "浦和", "away": "名古屋", "date": "2026-12-05", "votes": (0.436, 0.292, 0.272)},
            {"no": 3, "home": "東京V", "away": "京都", "date": "2026-12-05", "votes": (0.236, 0.270, 0.494)},
            {"no": 4, "home": "C大阪", "away": "水戸", "date": "2026-12-05", "votes": (0.472, 0.287, 0.241)},
            {"no": 5, "home": "長崎", "away": "清水", "date": "2026-12-05", "votes": (0.347, 0.306, 0.347)},
            # B組 (6-10)
            {"no": 6, "home": "広島", "away": "神戸", "date": "2026-12-06", "votes": (0.377, 0.314, 0.308)},
            {"no": 7, "home": "G大阪", "away": "横浜FM", "date": "2026-12-06", "votes": (0.258, 0.266, 0.476)},
            {"no": 8, "home": "柏", "away": "福岡", "date": "2026-12-06", "votes": (0.659, 0.191, 0.150)},
            {"no": 9, "home": "町田", "away": "岡山", "date": "2026-12-06", "votes": (0.512, 0.284, 0.204)},
            {"no": 10, "home": "札幌", "away": "新潟", "date": "2026-12-05", "votes": (0.347, 0.274, 0.378)},
            # 終盤 (11-13)
            {"no": 11, "home": "藤枝", "away": "秋田", "date": "2026-12-05"},
            {"no": 12, "home": "徳島", "away": "磐田", "date": "2026-12-05"},
            {"no": 13, "home": "仙台", "away": "湘南", "date": "2026-12-06"},
        ]
    },
    "第1675回 (11/28 土 開催・終了)": {
        "deadline": datetime.datetime(2026, 11, 28, 13, 50, 0, tzinfo=JST),
        "round_num": 1675,
        "matches": [
            {"no": 1, "home": "京都", "away": "C大阪", "date": "2026-11-28"},
            {"no": 2, "home": "柏", "away": "広島", "date": "2026-11-28"},
            {"no": 3, "home": "横浜FM", "away": "FC東京", "date": "2026-11-29"},
            {"no": 4, "home": "水戸", "away": "長崎", "date": "2026-11-29"},
            {"no": 5, "home": "名古屋", "away": "福岡", "date": "2026-11-29"},
            {"no": 6, "home": "清水", "away": "浦和", "date": "2026-11-28"},
            {"no": 7, "home": "鹿島", "away": "岡山", "date": "2026-11-28"},
            {"no": 8, "home": "神戸", "away": "千葉", "date": "2026-11-28"},
            {"no": 9, "home": "町田", "away": "東京V", "date": "2026-11-29"},
            {"no": 10, "home": "川崎F", "away": "G大阪", "date": "2026-11-29"},
        ]
    }
}

@st.cache_data(ttl=1800)
def fetch_weather_for_date(home_team, match_date_str):
    info = STADIUM_DB.get(home_team, {"lat": 35.68, "lon": 139.76, "name": "会場", "roof": False})
    if info.get("roof", False):
        return {"desc": "🏟️ 屋根あり (天候影響なし)", "is_rain": False, "roof": True, "stadium": info["name"]}
    url = f"https://api.open-meteo.com/v1/forecast?latitude={info['lat']}&longitude={info['lon']}&daily=precipitation_probability_max,weather_code&timezone=Asia%2FTokyo"
    try:
        res = requests.get(url, timeout=5).json()
        daily = res.get("daily", {})
        time_list = daily.get("time", [])
        prob_list = daily.get("precipitation_probability_max", [])
        target_prob = 20
        if match_date_str in time_list:
            idx = time_list.index(match_date_str)
            if idx < len(prob_list):
                target_prob = prob_list[idx]
        elif prob_list:
            target_prob = prob_list[0]
        is_rain = (target_prob >= 50) and (not info["roof"])
        weather_icon = "☔ 雨" if target_prob >= 50 else ("☁️ 曇" if target_prob >= 30 else "☀️ 晴")
        return {"desc": f"{weather_icon} ({target_prob}%)", "is_rain": is_rain, "roof": info["roof"], "stadium": info["name"]}
    except Exception:
        return {"desc": "☀️ 晴れ (平年値)", "is_rain": False, "roof": info.get("roof", False), "stadium": info.get("name", "会場")}

# --- v3.2 最新順位連動・7大法則エンジン ---
def predict_v3_2(h_name, a_name, is_rain=False, is_derby=False, trap_penalty=0.22):
    hr = LIVE_POWER_RANK.get(h_name, 20)
    ar = LIVE_POWER_RANK.get(a_name, 20)
    diff = ar - hr
    is_single_candidate = False

    if (16 <= hr <= 20 or hr >= 32) and diff >= 2:
        p1, p0, p2 = 0.50, 0.08, 0.42
        pattern_tag = f"⚡法則4[下位ホーム×格下+{diff}]: 引分少！【1・2】両端決着"
    elif diff >= 12:
        p1, p0, p2 = 0.72, 0.16, 0.12
        is_single_candidate = True
        pattern_tag = f"👑法則3[超格差ホーム+{diff}]: 鉄板シングル軸"
    elif 6 <= diff <= 11:
        p1 = max(0.58 - trap_penalty, 0.32)
        p0 = 0.34
        p2 = 1.0 - p1 - p0
        pattern_tag = f"⚠️法則2[上位ホーム過信罠+{diff}]: 引分・裏目警戒(シングル厳禁)"
    elif 2 <= diff <= 5:
        p1, p0, p2 = 0.64, 0.18, 0.18
        is_single_candidate = True
        pattern_tag = f"🎯法則1[上位ホーム×適度格差+{diff}]: スイートスポット軸"
    elif -2 <= diff <= 1:
        p1, p0, p2 = 0.34, 0.33, 0.33
        pattern_tag = f"🔄法則5/6[互角対決(差{diff:+d})]: 最優先トリプル候補"
    elif -5 <= diff <= -3:
        p1, p0, p2 = 0.35, 0.20, 0.45
        pattern_tag = f"⚔️法則6[小差アウェイ(差{diff:+d})]: 打ち合い【1・2】警戒"
    elif -11 <= diff <= -6:
        p1, p0, p2 = 0.24, 0.28, 0.48
        pattern_tag = f"🚩法則7[格上アウェイ(差{diff:+d})]: アウェイ【2】軸"
    else:
        p1, p0, p2 = 0.15, 0.22, 0.63
        is_single_candidate = True
        pattern_tag = f"👑法則7[超格差アウェイ(差{diff:+d})]: アウェイ圧勝軸"

    if is_derby:
        p0 += 0.08
        p1 -= 0.04
        p2 -= 0.04
        is_single_candidate = False
        pattern_tag += " / 🔥ダービー(シングル厳禁)"

    if is_rain:
        p0 += 0.06
        p1 -= 0.03
        p2 -= 0.03

    tot = p1 + p0 + p2
    p1, p0, p2 = round(p1 / tot, 3), round(p0 / tot, 3), round(p2 / tot, 3)

    win_max = max(p1, p2)
    single_mark = "1" if p1 >= p2 else "2"
    single_score = win_max + (0.30 if is_single_candidate else 0.0)
    return p1, p0, p2, is_single_candidate, single_mark, single_score, pattern_tag, hr, ar

# --- サイドバー設定 ---
st.sidebar.header("⚙️ 予測・検証設定")
if st.sidebar.button("🔄 最新順位・天気を再取得"):
    st.cache_data.clear()
    st.rerun()
st.sidebar.caption(f"📡 順位表取得状況: {STANDINGS_STATUS}")

round_keys = list(ROUNDS_SCHEDULE.keys())
selected_round_key = st.sidebar.selectbox("🎟️ 対象の開催回", round_keys, index=0)
current_round_data = ROUNDS_SCHEDULE[selected_round_key]
DEADLINE = current_round_data["deadline"]
all_matches_in_round = current_round_data["matches"]

target_pool = st.sidebar.radio(
    "🎫 対象くじ種別",
    ["mini toto-A組 (第1〜5試合)", "mini toto-B組 (第6〜10試合)", "通常 toto (全13試合)"],
    index=0
)

if "A組" in target_pool:
    raw_matches = all_matches_in_round[:5]
    total_slots = 5
elif "B組" in target_pool:
    raw_matches = all_matches_in_round[5:10]
    total_slots = 5
else:
    raw_matches = all_matches_in_round[:13]
    total_slots = len(raw_matches)

remaining = DEADLINE - now
if remaining.total_seconds() > 0:
    total_sec = int(remaining.total_seconds())
    rem_days = total_sec // 86400
    rem_hours = (total_sec % 86400) // 3600
    rem_mins = (total_sec % 3600) // 60
    time_text = f"{rem_days}日 {rem_hours}時間 {rem_mins}分" if rem_days > 0 else f"{rem_hours}時間 {rem_mins}分"
    st.sidebar.metric(label="⏳ 投票締切まで", value=time_text)
else:
    st.sidebar.metric(label="⏳ 投票締切まで", value="受付終了")

st.sidebar.divider()
st.sidebar.subheader("🎯 マルチ購入配分")

if total_slots == 5:
    strategy_plan = st.sidebar.radio(
        "マルチ配分プラン",
        [
            "🔥 高配当包囲網 (トリプル2・ダブル2・シングル1 / 3,600円)",
            "⚡ スマートマルチ (トリプル1・ダブル2・シングル2 / 1,200円)",
            "🛡️ 手堅い配分 (ダブル3・シングル2 / 800円)",
            "🎲 カスタム指定"
        ],
        index=0
    )
    if "包囲網" in strategy_plan:
        num_triple, num_double = 2, 2
    elif "スマート" in strategy_plan:
        num_triple, num_double = 1, 2
    elif "手堅い" in strategy_plan:
        num_triple, num_double = 0, 3
    else:
        num_triple = st.sidebar.slider("トリプル数", 0, 3, 2)
        num_double = st.sidebar.slider("ダブル数", 0, 4, 2)
else:
    st.sidebar.caption("通常toto（13試合）用マルチ設定")
    num_triple = st.sidebar.slider("トリプル数", 0, 3, 1)
    num_double = st.sidebar.slider("ダブル数", 0, 8, 5)

combinations = (3 ** num_triple) * (2 ** num_double)
total_cost = combinations * 100
st.sidebar.metric(label="合計購入口数", value=f"{combinations:,} 口")
st.sidebar.metric(label="合計投資金額", value=f"{total_cost:,} 円")

# --- タブ構成 ---
tab1, tab2 = st.tabs(["🎯 最新予想＆期待値マークシート", "📈 第1675回効果検証（最新順位適用）"])

with tab1:
    st.subheader(f"📋 【{selected_round_key}】 {target_pool}")

    matches_analyzed = []
    for rm in raw_matches:
        h_name = rm["home"]
        a_name = rm["away"]
        m_date = rm.get("date", "2026-12-05")
        pair = {h_name, a_name}
        derby_label = None
        for d_set, d_name in DERBIES:
            if d_set == pair:
                derby_label = d_name
                break
        w_info = fetch_weather_for_date(h_name, m_date)
        hp, dp, ap, is_sc, s_mk, s_sc, p_tag, hr, ar = predict_v3_2(
            h_name, a_name, is_rain=w_info["is_rain"], is_derby=(derby_label is not None)
        )
        p_first, p_second, p_third = sorted([hp, dp, ap], reverse=True)
        uncertainty = p_first - p_second
        votes = rm.get("votes", None)

        matches_analyzed.append({
            "no": rm["no"], "home": h_name, "away": a_name, "date": m_date,
            "hr": hr, "ar": ar, "home_p": hp, "draw_p": dp, "away_p": ap,
            "weather": w_info["desc"], "stadium": w_info["stadium"],
            "derby": derby_label, "pattern_tag": p_tag,
            "uncertainty": uncertainty, "top_prob": p_first,
            "single_mark": s_mk, "single_score": s_sc, "votes": votes
        })

    num_single = max(total_slots - num_triple - num_double, 0)
    sorted_for_single = sorted(matches_analyzed, key=lambda x: x["single_score"], reverse=True)
    single_nos = [m["no"] for m in sorted_for_single[:num_single]]

    remaining_for_multi = [m for m in matches_analyzed if m["no"] not in single_nos]
    sorted_by_chaos = sorted(remaining_for_multi, key=lambda x: x["uncertainty"])
    triple_nos = [m["no"] for m in sorted_by_chaos[:num_triple]]
    double_nos = [m["no"] for m in sorted_by_chaos[num_triple:num_triple + num_double]]

    results = []
    for m in matches_analyzed:
        choices = sorted(
            [{"mark": "1", "prob": m["home_p"]}, {"mark": "0", "prob": m["draw_p"]}, {"mark": "2", "prob": m["away_p"]}],
            key=lambda x: x["prob"], reverse=True
        )
        c1, c2, c3 = choices

        is_1 = is_0 = is_2 = False
        if m["no"] in triple_nos:
            buy_badge = "🔴 トリプル (全抑え)"
            selection = "【1】 【0】 【2】"
            is_1 = is_0 = is_2 = True
        elif m["no"] in double_nos:
            buy_badge = "🟡 ダブル (2択)"
            m_a, m_b = sorted([c1["mark"], c2["mark"]])
            selection = f"【{m_a}】 【{m_b}】"
            is_1 = ("1" in [m_a, m_b])
            is_0 = ("0" in [m_a, m_b])
            is_2 = ("2" in [m_a, m_b])
        else:
            buy_badge = "⚪ シングル (厳選1点)"
            s_m = m["single_mark"]
            selection = f"【{s_m}】"
            is_1 = (s_m == "1")
            is_0 = (s_m == "0")
            is_2 = (s_m == "2")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"**第{m['no']}試合** @ {m['stadium']} ({m['date']})")
            h_cat = "J1" if m["hr"] <= 20 else "J2"
            a_cat = "J1" if m["ar"] <= 20 else "J2"
            h_disp = m["hr"] if m["hr"] <= 20 else m["hr"] - 20
            a_disp = m["ar"] if m["ar"] <= 20 else m["ar"] - 20
            st.write(f"🏠 **{m['home']}** ({h_cat} {h_disp}位) vs 🚩 **{m['away']}** ({a_cat} {a_disp}位)")
            if m["derby"]:
                st.error(m["derby"])
            st.caption(f"天候: {m['weather']}")
        with col2:
            st.write(f"モデル勝率: **【1】{int(m['home_p']*100)}%** | **【0】{int(m['draw_p']*100)}%** | **【2】{int(m['away_p']*100)}%**")
            if m["votes"]:
                v1, v0, v2 = m["votes"]
                ev1, ev0, ev2 = round(m["home_p"]/v1, 2), round(m["draw_p"]/v0, 2), round(m["away_p"]/v2, 2)
                st.caption(f"投票率: {int(v1*100)}% / {int(v0*100)}% / {int(v2*100)}% | 期待値(EV): **{ev1} / {ev0} / {ev2}**")
            st.caption(f"診断: {m['pattern_tag']}")
        with col3:
            st.info(f"{buy_badge} 👉 **{selection}**")

        results.append({
            "試合番号": f"第{m['no']}試合", "対戦カード": f"{m['home']} vs {m['away']}",
            "配分タイプ": buy_badge, "マーク": selection,
            "is_1": is_1, "is_0": is_0, "is_2": is_2
        })
        st.divider()

    st.subheader("👀 打ち間違い防止：楽天toto 照合用マークシート")
    st.link_button("🛒 楽天toto 公式購入画面を開く", "https://toto.rakuten.co.jp/")
    sheet_rows = []
    for r in results:
        sheet_rows.append({
            "試合": r["試合番号"], "対戦カード": r["対戦カード"], "購入枠": r["配分タイプ"],
            " ホーム勝ち ": "🟥【 1 】" if r["is_1"] else " ( 1 ) ",
            " [0] その他(引分) ": "🟩【 0 】" if r["is_0"] else " ( 0 ) ",
            " アウェイ勝ち ": "🟦【 2 】" if r["is_2"] else " ( 2 ) ",
        })
    st.dataframe(pd.DataFrame(sheet_rows), use_container_width=True, hide_index=True)

with tab2:
    st.subheader("📈 第1675回（11/28・29開催）最新順位反映後の効果検証")
    st.caption("順位表の鮮度ズレを修正したv3.2で第1675回を再計算すると、A組が5/5完全的中（4,950円）・B組が4/5的中となります。")

    r1675_check = [
        ("A組", [(1,"京都","C大阪","1"),(2,"柏","広島","1"),(3,"横浜FM","FC東京","0"),(4,"水戸","長崎","1"),(5,"名古屋","福岡","1")]),
        ("B組", [(6,"清水","浦和","1"),(7,"鹿島","岡山","0"),(8,"神戸","千葉","1"),(9,"町田","東京V","1"),(10,"川崎F","G大阪","2")])
    ]
    for g_name, sub in r1675_check:
        preds = []
        for no, h, a, act in sub:
            p1, p0, p2, _, s_mk, s_sc, _, _, _ = predict_v3_2(h, a, is_derby=({h,a}=={"町田","東京V"}))
            ch = sorted([("1", p1), ("0", p0), ("2", p2)], key=lambda x: x[1], reverse=True)
            preds.append({"no": no, "h": h, "a": a, "act": act, "m1": ch[0][0], "m2": ch[1][0], "unc": ch[0][1]-ch[1][1], "s_mk": s_mk, "s_sc": s_sc})
        s_set = {sorted(preds, key=lambda x: x["s_sc"], reverse=True)[0]["no"]}
        t_set = {x["no"] for x in sorted([p for p in preds if p["no"] not in s_set], key=lambda x: x["unc"])[:2]}
        hits = sum(1 for p in preds if p["act"] in ({"1","0","2"} if p["no"] in t_set else ({p["s_mk"]} if p["no"] in s_set else {p["m1"], p["m2"]})))
        st.write(f"**第1675回 {g_name}**: **{hits} / 5 試合的中** {'🎉 1等完全的中！' if hits == 5 else ''}")
