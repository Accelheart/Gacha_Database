from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "@!Neverboomerlux129",
    "database": "gacha_db",
}

def run_query(sql, params=None):
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cols = [desc[0] for desc in cur.description] if cur.description else []
    cur.close()
    conn.close()
    return cols, rows

QUERIES = {
    "q1_inventory_by_player": {
        "title": "Player Inventory (copies owned)",
        "sql": """
            SELECT p.username, c.name AS item, i.copies_owned, i.first_obtained_date
            FROM Inventory i
            JOIN Player p ON i.player_id = p.player_id
            JOIN `Character` c ON i.character_id = c.character_id
            ORDER BY p.username, c.name;
        """
    },
    "q2_pull_history": {
        "title": "Pull History (by player, banner, result)",
        "sql": """
            SELECT p.username, b.banner_name, c.name AS result, pu.pull_date
            FROM Pull pu
            JOIN Player p ON pu.player_id = p.player_id
            JOIN Banner b ON pu.banner_id = b.banner_id
            JOIN `Character` c ON pu.character_id = c.character_id
            ORDER BY pu.pull_date DESC, p.username;
        """
    },
    "q3_banner_pool": {
        "title": "Characters/Items Available on Each Banner",
        "sql": """
            SELECT b.banner_name, c.name AS item, r.rarity_name
            FROM Banner_Character bc
            JOIN Banner b ON bc.banner_id = b.banner_id
            JOIN `Character` c ON bc.character_id = c.character_id
            JOIN Rarity r ON c.rarity_id = r.rarity_id
            ORDER BY b.banner_name, r.rarity_id DESC, c.name;
        """
    },
    "q4_rarity_counts_per_player": {
        "title": "Rarity Breakdown Per Player (using Inventory)",
        "sql": """
            SELECT p.username, r.rarity_name, SUM(i.copies_owned) AS total_copies
            FROM Inventory i
            JOIN Player p ON i.player_id = p.player_id
            JOIN `Character` c ON i.character_id = c.character_id
            JOIN Rarity r ON c.rarity_id = r.rarity_id
            GROUP BY p.username, r.rarity_name
            ORDER BY p.username, r.rarity_id DESC;
        """
    },
    "q5_top_pulled_items": {
        "title": "Most Pulled Results Overall",
        "sql": """
            SELECT c.name AS result, r.rarity_name, COUNT(*) AS times_pulled
            FROM Pull pu
            JOIN `Character` c ON pu.character_id = c.character_id
            JOIN Rarity r ON c.rarity_id = r.rarity_id
            GROUP BY c.character_id, c.name, r.rarity_name
            ORDER BY times_pulled DESC, c.name;
        """
    },
}

@app.route("/")
def index():
    return render_template("index.html", queries=QUERIES)

@app.route("/run")
def run():
    qid = request.args.get("qid")
    if qid not in QUERIES:
        return "Unknown query", 400

    q = QUERIES[qid]
    cols, rows = run_query(q["sql"])
    return render_template("results.html", title=q["title"], columns=cols, rows=rows)

if __name__ == "__main__":
    app.run(debug=True)