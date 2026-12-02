from datetime import datetime
from flask import Flask, request, render_template
import random  # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

URANAI_TABLE = [5, 1, 3, 2, 4]
URANAI_MESSAGES = {
    5: "最高の一日になります！何事もうまくいくでしょう。",
    4: "良いことがありそうです。積極的に行動しましょう。",
    3: "平穏な一日です。いつも通りのペースを大切に。",
    2: "少し注意が必要な日です。忘れ物に気をつけましょう。",
    1: "今日は無理をせず、ゆっくり休むのが吉です。",
}


def judge_uranai(birthday_str: str, name: str) -> tuple[int, str]:
    cleaned_name = name.strip()
    if not birthday_str or not cleaned_name:
        return 1, "入力不備で占えませんでした"

    try:
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        return 1, "入力不備で占えませんでした"

    today_int = int(datetime.now().strftime("%Y%m%d"))
    birth_int = int(birth_date.strftime("%Y%m%d"))
    diff = abs(today_int - birth_int)
    index = (diff * len(cleaned_name)) % 5
    rank = URANAI_TABLE[index]
    return rank, URANAI_MESSAGES[rank]


# 1. プロジェクトのトップ
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():
    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"

    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # 接待モード（チェックボックス）の取得
    is_settai = bool(request.form.get("is_settai"))

    if is_settai:
        # 接待モードON時は、未選択（None）ならグー（"rock"）扱いとし、必ず負ける手をCPUに設定
        if not hand:
            hand = "rock"

        if hand == "rock":
            cpu = "scissor"
        elif hand == "scissor":
            cpu = "paper"
        elif hand == "paper":
            cpu = "rock"
        else:
            cpu = "scissor"
    else:
        # リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # プレイヤーが勝った場合のみ True
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    return render_template(
        'janken_play.html',
        result_message=result_message,
        name=name,
        hand=hand,
        cpu=cpu,
        is_win=is_win,
    )


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    birthday_str = request.form.get("birthday", "").strip()
    name = request.form.get("name", "").strip()
    rank, result_message = judge_uranai(birthday_str, name)
    return render_template(
        'uranai_play.html',
        name=name if name else "未入力",
        birthday=birthday_str if birthday_str else "未入力",
        rank=rank,
        result_message=result_message,
    )


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)