from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json
import os

# Config
VISITORS_FILE = "visitors.json"
app = Flask(__name__)
app.secret_key = "numy_secret"

# Global data
battles = 0

ratings = {
    "bhagat": 1500,
    "mahatma": 1500
}

clicks = {
    "bhagat": 0,
    "mahatma": 0
}


# -------------------------
# HELPER FUNCTIONS
# -------------------------

def get_visitors():
    if os.path.exists(VISITORS_FILE):
        with open(VISITORS_FILE, "r") as f:
            return json.load(f).get("visitors", 0)
    return 0


def increment_visitors():
    visitors = get_visitors() + 1
    with open(VISITORS_FILE, "w") as f:
        json.dump({"visitors": visitors}, f)
    return visitors


# -------------------------
# ROUTES
# -------------------------

@app.route("/")
def home():
    current_visitors = increment_visitors()
    return render_template(
        "IPL-1.html",
        visitors=current_visitors,
        battles=battles,
        ratings=ratings
    )


@app.route("/vote", methods=["POST"])
def vote():
    global battles
    if session.get("voted"):
        return jsonify({
            "status": "already_voted",
            "ratings": ratings,
            "clicks": clicks
        })

    data = request.get_json()
    winner = data["team"]  # comes as "bhagat" or "mahatma" from JS

    if winner == "bhagat":
        loser = "mahatma"
    else:
        loser = "bhagat"

    clicks[winner] += 1

    Ra = ratings[winner]
    Rb = ratings[loser]
    K = 32

    Ea = 1 / (1 + 10 ** ((Rb - Ra) / 400))
    Eb = 1 / (1 + 10 ** ((Ra - Rb) / 400))

    ratings[winner] = round(Ra + K * (1 - Ea))
    ratings[loser] = round(Rb + K * (0 - Eb))

    session["voted"] = True
    battles += 1

    return jsonify({
        "status": "success",
        "ratings": ratings,
        "clicks": clicks
    })


# -------------------------
# MY OWN VOTE RESET (only for you)
# -------------------------

@app.route("/refresh-my-vote")
def refresh_my_vote():
    session.pop("voted", None)
    return redirect(url_for("home"))


# -------------------------
# LIVE STATS PAGE (public)
# -------------------------

@app.route("/numy-pie-stats")
def stats():
    total_visitors = get_visitors()
    total_battles = clicks["bhagat"] + clicks["mahatma"]
    return f"""
    <h1>📊 NUMY PIE STATS</h1>
    <h2>Total Visitors 👀 : {total_visitors}</h2>
    <h2>Total Battles Played 🎮 : {total_battles}</h2>
    <h3>Total Bhagat Singh Votes 🔴 : {clicks['bhagat']}</h3>
    <h3>Total Mahatma Gandhi Votes 🟠 : {clicks['mahatma']}</h3>
    """


# -------------------------
# STATIC PAGES
# -------------------------

@app.route("/about.html")
def about():
    return render_template("about.html")


@app.route("/feedback.html")
def feedback():
    return render_template("feedback.html")


@app.route("/contact.html")
def contact():
    return render_template("contact.html")


@app.route("/idea.html")
def idea():
    return render_template("idea.html")


# -------------------------
# RUN APP
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)