# focus_arena_full.py
import streamlit as st
import time, json, random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ----------------------------
# ---------- SETTINGS --------
# ----------------------------
DATA_FILE = "focus_data_full.json"
XP_PER_ROUND = 10
XP_FOR_DATE_NIGHT = 100
BADGE_DEFINITIONS = {
    "Newbie Ninja": {"xp": 10, "desc": "First XP earned!"},
    "Focus Queen": {"streak": 7, "desc": "7-day streak!"},
    "Consistency Champ": {"xp": 200, "desc": "200 XP total!"},
    "Power Couple": {"date_nights": 5, "desc": "Earned 5 date nights together!"}
}
AFFIRMATIONS = [
    "You’re building momentum — one minute at a time.",
    "Small wins stack into huge ones. Keep going!",
    "Focused and fierce — you got this.",
    "Distraction noticed = power regained. Nice catch!"
]
REWARD_MESSAGES = [
    "Focus level: legendary. Go cash in that date night 👀",
    "XP unlocked = one romantic dinner pass 💐",
    "All that focus energy deserves a candle and dessert 🍰",
    "You just earned a cozy night out — no distractions allowed 😌",
    "You + consistency = power-couple vibes 🔥",
    "Achievement unlocked: time to celebrate your wins together 🎉"
]
POWERUPS = {
    "Double XP (1 round)": {"cost": 50, "effect": "double_next"},
    "Shield (extra life next round)": {"cost": 40, "effect": "shield_next"},
}

# ----------------------------
# ----- Data persistence -----
# ----------------------------
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "users": {},  # name -> dict with xp, streak, last_date, xp_log, date_nights, badges
            "sessions": [],  # session history entries
            "global": {"total_xp": 0}
        }

def save_data(d):
    with open(DATA_FILE, "w") as f:
        json.dump(d, f, default=str)

data = load_data()

# ----------------------------
# ---- helper functions ------
# ----------------------------
def ensure_user(user):
    if user not in data["users"]:
        data["users"][user] = {
            "xp": 0,
            "streak": 0,
            "last_date": "",
            "xp_log": [],  # list of [date, xp]
            "date_nights": 0,
            "badges": [],
            "powerups": {}
        }

def award_xp(user, xp):
    ensure_user(user)
    u = data["users"][user]
    u["xp"] += xp
    today = datetime.today().strftime("%Y-%m-%d")
    u["xp_log"].append([today, xp])
    data["global"]["total_xp"] += xp
    # streak logic
    if u["last_date"] != today:
        # if last_date was yesterday then increment streak, else reset to 1
        try:
            last = datetime.strptime(u["last_date"], "%Y-%m-%d")
            if last.date() == (datetime.today().date() - timedelta(days=1)):
                u["streak"] += 1
            else:
                u["streak"] = 1
        except:
            u["streak"] = 1
        u["last_date"] = today
    # badges
    check_badges(user)
    save_data(data)

def check_date_night(user):
    ensure_user(user)
    u = data["users"][user]
    unlocked = 0
    while u["xp"] >= (u["date_nights"] + 1) * XP_FOR_DATE_NIGHT:
        u["date_nights"] += 1
        unlocked += 1
    save_data(data)
    return unlocked

def check_badges(user):
    ensure_user(user)
    u = data["users"][user]
    earned = []
    for bname, cond in BADGE_DEFINITIONS.items():
        if bname in u["badges"]:
            continue
        ok = True
        # xp cond
        if "xp" in cond and u["xp"] < cond["xp"]:
            ok = False
        if "streak" in cond and u["streak"] < cond["streak"]:
            ok = False
        if "date_nights" in cond and u["date_nights"] < cond["date_nights"]:
            ok = False
        if ok:
            u["badges"].append(bname)
            earned.append(bname)
    if earned:
        # store session history note
        data["sessions"].append({
            "time": datetime.now().isoformat(),
            "type": "badge",
            "user": user,
            "badges": earned
        })
    save_data(data)
    return earned

def log_session(user, duration, lives, distracted_count, xp_earned, notes=""):
    entry = {
        "time": datetime.now().isoformat(),
        "user": user,
        "duration": duration,
        "lives": lives,
        "distracted_count": distracted_count,
        "xp": xp_earned,
        "notes": notes
    }
    data["sessions"].append(entry)
    save_data(data)

def spend_xp_for_powerup(user, powerup_key):
    ensure_user(user)
    u = data["users"][user]
    if powerup_key not in POWERUPS:
        return False, "No such powerup"
    cost = POWERUPS[powerup_key]["cost"]
    if u["xp"] < cost:
        return False, "Not enough XP"
    u["xp"] -= cost
    # give effect token
    u["powerups"][POWERUPS[powerup_key]["effect"]] = u["powerups"].get(POWERUPS[powerup_key]["effect"], 0) + 1
    save_data(data)
    return True, "Purchased"

# ----------------------------
# --------- UI STUFF ---------
# ----------------------------
st.set_page_config(page_title="Focus Arena Full", layout="wide", initial_sidebar_state="expanded")
# Simple CSS for pastel theme
st.markdown("""
<style>
   .stApp { background: linear-gradient(180deg,#fffaf0, #fff6fb); }
   .big-title { font-size:34px; font-weight:700; color:#ff3b6b; }
   .muted { color:#555; }
   .card { background: white; padding: 12px; border-radius:12px; box-shadow: 0 4px 12px rgba(0,0,0,0.04); }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="big-title">💞 Focus Arena: Ultimate Couple + Solo Mode</div>', unsafe_allow_html=True)
st.markdown("> Train focus. Earn XP. Unlock date nights. Stay cute. Stay disciplined. ✨")

# --- user selection / personalization ---
col1, col2 = st.columns([1, 2])
with col1:
    st.header("Profile")
    mode = st.radio("Mode", ["Solo", "Couple"])
    if mode == "Solo":
        user = st.text_input("Your name", value="You")
        partner = None
    else:
        user = st.text_input("Your name", value="You")
        partner = st.text_input("Partner name", value="Partner")
    ensure_user(user)
    if partner:
        ensure_user(partner)
    greet = f"Welcome back, {user} ✨"
    st.write(greet)
    if st.button("Surprise affirmation"):
        st.success(random.choice(AFFIRMATIONS))

with col2:
    st.header("Quick Stats")
    u = data["users"].get(user, {"xp":0,"streak":0,"date_nights":0,"badges":[]})
    st.metric("XP", u.get("xp",0))
    st.metric("Streak (days)", u.get("streak",0))
    st.metric("Date Nights", u.get("date_nights",0))
    if partner:
        p = data["users"].get(partner, {"xp":0,"streak":0,"date_nights":0})
        st.write(f"**Partner**: {partner} — XP {p.get('xp',0)} | Date Nights {p.get('date_nights',0)}")

st.markdown("---")

# ---------------------
# Left column: actions
# ---------------------
left, mid, right = st.columns([1,1,1])

with left:
    st.subheader("⚔️ Start Focus Round")
    duration = st.slider("Focus time (minutes)", 5, 60, 25)
    lives = st.slider("Distraction lives", 1, 5, 3)
    fast_mode = st.checkbox("⚡ Fast test mode (1 sec = 1 min)", value=False)
    use_powerups_next = False

    # Show available powerups
    st.markdown("**Power-ups Shop**")
    ensure_user(user)
    u = data["users"][user]
    cols = st.columns(len(POWERUPS))
    for i, (k, v) in enumerate(POWERUPS.items()):
        with cols[i]:
            st.write(f"**{k}**")
            st.write(f"Cost: {v['cost']} XP")
            if st.button(f"Buy {k}", key=f"buy_{i}"):
                ok, msg = spend_xp_for_powerup(user, k)
                if ok:
                    st.success("Purchased!")
                else:
                    st.error(msg)

    start = st.button("🚀 Start Round")
    if start:
        # apply powerups
        double_next = u["powerups"].get("double_next", 0)
        shield_next = u["powerups"].get("shield_next", 0)
        lives_left = lives + (1 if shield_next > 0 else 0)
        if shield_next > 0:
            u["powerups"]["shield_next"] -= 1
            if u["powerups"]["shield_next"] == 0:
                del u["powerups"]["shield_next"]
        st.write(f"Starting round: {duration} min | Lives: {lives_left}")
        progress = st.progress(0)
        distracted = 0
        stopped_early = False

        # loop minutes
        for minute in range(duration):
            progress.progress((minute+1)/duration)
            st.info(f"Minute {minute+1}/{duration} | Lives left: {lives_left}")
            # wait: fast mode or real
            time.sleep(1 if fast_mode else 60)

            # distraction button (user manually presses if distracted)
            if st.button(f"😅 I got distracted (minute {minute+1})", key=f"dist_{minute}"):
                distracted += 1
                lives_left -= 1
                st.warning(f"Lost a life! {lives_left} left.")
                if lives_left <= 0:
                    st.error("💀 Out of lives. Round ended.")
                    stopped_early = True
                    break
        # award results
        xp_earned = 0
        if not stopped_early:
            xp_earned = XP_PER_ROUND * (2 if double_next and double_next > 0 else 1)
            # consume double powerup
            if double_next and double_next > 0:
                u["powerups"]["double_next"] -= 1
                if u["powerups"]["double_next"] == 0:
                    del u["powerups"]["double_next"]
            award_xp(user, xp_earned)
            st.balloons()
            st.success(f"Round complete! +{xp_earned} XP")
            # log session & check date night
            log_session(user, duration, lives, distracted, xp_earned)
            unlocked = check_date_night(user)
            if unlocked:
                msg = random.choice(REWARD_MESSAGES)
                st.info(msg)
        else:
            # log partial session
            log_session(user, duration, lives, distracted, xp_earned, notes="stopped early")

with mid:
    st.subheader("🎯 Goals & Weekly Challenges")
    # weekly challenge: complete N rounds this week
    st.write("Weekly challenge: Complete 5 rounds this week to earn 50 XP bonus.")
    this_week = datetime.today().isocalendar()[1]
    # compute sessions this week for user
    user_sessions = [s for s in data["sessions"] if s.get("user")==user]
    week_count = 0
    for s in user_sessions:
        try:
            t = datetime.fromisoformat(s["time"])
            if t.isocalendar()[1] == this_week:
                week_count += 1
        except:
            pass
    st.write(f"Rounds completed this week: **{week_count}**")
    if week_count >= 5:
        st.success("Weekly challenge completed! +50 XP bonus")
        # only give bonus once per week — track using xp_log entries with special tag; for simplicity, check a global marker
        marker = f"weekly_bonus_{this_week}_{user}"
        if not any(sess.get("type")==marker for sess in data["sessions"]):
            award_xp(user, 50)
            data["sessions"].append({"time":datetime.now().isoformat(), "type": marker, "user":user})
            save_data(data)

    st.markdown("---")
    st.subheader("🏅 Badges")
    ensure_user(user)
    u = data["users"][user]
    if u["badges"]:
        for b in u["badges"]:
            st.write(f"• **{b}** — {BADGE_DEFINITIONS.get(b, {}).get('desc','')}")
    else:
        st.write("No badges yet — start stacking XP!")

    st.markdown("---")
    st.subheader("🎵 Focus Playlist (suggested)")
    st.write("Open your own playlist in Spotify / YouTube and play it while you focus.")
    st.write("Example vibes: Lo-fi, Study Beats, Minimal Electronica.")

with right:
    st.subheader("📚 Session History & Analytics")
    # show recent sessions
    recent = data["sessions"][-10:][::-1]
    if recent:
        for s in recent:
            t = s.get("time", "")
            typ = s.get("type", "session")
            if typ == "badge":
                st.info(f"{t[:19]} — Badges earned: {', '.join(s.get('badges',[]))}")
            else:
                st.write(f"{t[:19]} — {s.get('user')} | dur: {s.get('duration')}m | xp: {s.get('xp')} | notes: {s.get('notes','')}")
    else:
        st.write("No sessions yet — start one to build history!")

    st.markdown("---")
    st.subheader("📈 XP Chart (last 30 days)")
    # aggregate user's xp_log
    ensure_user(user)
    u = data["users"][user]
    if u["xp_log"]:
        df = pd.DataFrame(u["xp_log"], columns=["date","xp"])
        df["date"] = pd.to_datetime(df["date"])
        last30 = df[df["date"] >= (datetime.today() - timedelta(days=30))]
        if not last30.empty:
            agg = last30.groupby("date").sum().reset_index()
            st.line_chart(agg.set_index("date"))
        else:
            st.write("No XP in last 30 days.")
    else:
        st.write("No XP yet.")

st.markdown("---")

# ---------------------
# Bottom: couple features
# ---------------------
st.subheader("💞 Couple Mode Extras")
if mode == "Couple":
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("Partner scoreboard")
        pu = data["users"].get(user, {})
        pp = data["users"].get(partner, {})
        st.write(f"{user}: XP {pu.get('xp',0)} | Date Nights {pu.get('date_nights',0)}")
        st.write(f"{partner}: XP {pp.get('xp',0)} | Date Nights {pp.get('date_nights',0)}")
    with col_b:
        st.write("Shared goals")
        # combined date nights
        shared_date_nights = pu.get("date_nights",0) + pp.get("date_nights",0)
        st.write(f"Combined Date Nights: {shared_date_nights}")
        if st.button("Redeem shared date night (use both XP balances)", key="redeem_shared"):
            # simple rule: both must have >= 50 XP to redeem one shared date night
            if pu.get("xp",0) >= 50 and pp.get("xp",0) >= 50:
                pu["xp"] -= 50
                pp["xp"] -= 50
                pu["date_nights"] += 1
                pp["date_nights"] += 1
                data["sessions"].append({"time":datetime.now().isoformat(),"type":"redeem","user":f"{user}+{partner}","notes":"shared date night redeemed"})
                save_data(data)
                st.success("Shared date night redeemed! Enjoy your time together 💫")
            else:
                st.error("Both partners need at least 50 XP each to redeem a shared date night.")

st.markdown("---")
st.write("Tips: Use fast mode for quick tests when building; switch to real mode for actual focus sessions. Customize reward messages or add private in-jokes in code (locally).")

# save at end
save_data(data)
