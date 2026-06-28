"""
우진쓰 패밀리 스케쥴 - 가족 일정관리 웹앱
가족: 성봉 + 윤모
서버: 성봉님 PC (Flask)
접속: http://100.109.94.9:5000 (Tailscale)
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from datetime import datetime, timedelta
import json
from pathlib import Path

app = Flask(__name__)
app.secret_key = "woo-jin-family-calendar-2026"

# 데이터 저장 경로
DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "events.json"

# 가족 멤버
FAMILY = {
    "성봉": {"pin": "0000", "color": "#3B82F6"},  # 파랑
    "윤모": {"pin": "1111", "color": "#10B981"},  # 초록
}

# 카테고리
CATEGORIES = {
    "🏥 병원": "#EF4444",
    "🏫 학교/유치원": "#8B5CF6",
    "👨‍👩‍👧 가족": "#F59E0B",
    "🎂 기념일": "#EC4899",
    "📋 기타": "#6B7280",
}


def load_events():
    """일정 데이터 불러오기"""
    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text("[]", encoding="utf-8")
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_events(events):
    """일정 데이터 저장"""
    DATA_FILE.write_text(
        json.dumps(events, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@app.route("/")
def index():
    """메인 달력 페이지"""
    if "user" not in session:
        return redirect(url_for("login"))

    events = load_events()
    return render_template(
        "calendar.html",
        user=session["user"],
        family=FAMILY,
        events=events,
        categories=list(CATEGORIES.keys()),
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    """로그인 (PIN)"""
    error = None
    if request.method == "POST":
        name = request.form.get("name")
        pin = request.form.get("pin")
        if name in FAMILY and FAMILY[name]["pin"] == pin:
            session["user"] = name
            return redirect(url_for("index"))
        error = "이름 또는 PIN이 잘못되었어요"

    return render_template("login.html", family=FAMILY, error=error)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


@app.route("/api/events", methods=["GET", "POST", "DELETE"])
def api_events():
    """일정 추가/조회/삭제"""
    if "user" not in session:
        return jsonify({"error": "로그인이 필요해요"}), 401

    events = load_events()

    if request.method == "GET":
        return jsonify(events)

    if request.method == "POST":
        data = request.json
        event = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "owner": session["user"],
            "title": data.get("title", "").strip(),
            "date": data.get("date", ""),  # YYYY-MM-DD
            "time": data.get("time", ""),  # HH:MM
            "category": data.get("category", "📋 기타"),
            "memo": data.get("memo", "").strip(),
            "created_at": datetime.now().isoformat(),
        }
        if not event["title"] or not event["date"]:
            return jsonify({"error": "제목과 날짜는 필수!"}), 400
        events.append(event)
        save_events(events)
        return jsonify({"success": True, "event": event})

    if request.method == "DELETE":
        event_id = request.args.get("id")
        events = [e for e in events if e["id"] != event_id]
        save_events(events)
        return jsonify({"success": True})


@app.route("/api/events/<event_id>", methods=["PUT"])
def update_event(event_id):
    """일정 수정"""
    if "user" not in session:
        return jsonify({"error": "로그인이 필요해요"}), 401
    events = load_events()
    data = request.json
    for e in events:
        if e["id"] == event_id:
            e.update({
                "title": data.get("title", e["title"]).strip(),
                "date": data.get("date", e["date"]),
                "time": data.get("time", e["time"]),
                "category": data.get("category", e["category"]),
                "memo": data.get("memo", e.get("memo", "")).strip(),
            })
            save_events(events)
            return jsonify({"success": True, "event": e})
    return jsonify({"error": "일정을 찾을 수 없어요"}), 404


if __name__ == "__main__":
    print("🏠 우진쓰 패밀리 스케쥴 시작!")
    print("👉 http://100.109.94.9:5000")
    print("👉 http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
