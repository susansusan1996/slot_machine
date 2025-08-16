from flask import Flask, render_template, request
import random, sqlite3, os
from datetime import datetime

app = Flask(__name__)

# 拉霸機可用圖案
symbols = ["🍒", "🍋", "🍊", "🍇", "⭐", "💎"]


# 初始化資料庫
def init_db():
    if not os.path.exists("slot.db"):
        conn = sqlite3.connect("slot.db")
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                result TEXT NOT NULL,
                message TEXT NOT NULL,
                play_time TEXT NOT NULL
            )
        """
        )
        conn.commit()
        conn.close()


# 儲存紀錄
def save_record(result, message):
    conn = sqlite3.connect("slot.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO records (result, message, play_time) VALUES (?, ?, ?)",
        (" ".join(result), message, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


# 讀取最近 N 筆紀錄
def get_records(limit=5):
    conn = sqlite3.connect("slot.db")
    c = conn.cursor()
    c.execute(
        "SELECT result, message, play_time FROM records ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    data = c.fetchall()
    conn.close()
    return data


@app.route("/", methods=["GET", "POST"])
def slot_machine():
    result = []
    message = ""

    if request.method == "POST":
        # 隨機產生三個圖案
        result = [random.choice(symbols) for _ in range(3)]

        # 判斷結果
        if result.count(result[0]) == 3:
            message = "🎉 恭喜！三個一樣，中大獎！"
        elif len(set(result)) == 2:
            message = "🤏 差一點！兩個一樣，獲得小獎！"
        else:
            message = "🤷‍♂️ 沒中獎，再試一次吧～"

        # 儲存到資料庫
        save_record(result, message)

    # 取得最近 5 筆紀錄
    records = get_records(5)

    return render_template(
        "index.html", result=result, message=message, records=records
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
