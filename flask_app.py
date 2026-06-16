from flask import Flask, render_template, request
from database import save_result, get_results
import os

from whisper_asr import transcribe
from scoring import calculate_score

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/", methods=["GET", "POST"])
def home():

    result = None

    if request.method == "POST":

        target = request.form["target"]

        audio = request.files["audio"]

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            audio.filename
        )

        audio.save(filepath)

        spoken = transcribe(filepath)

        score = calculate_score(
            target,
            spoken
        )

        if score >= 90:
            feedback = "Excellent pronunciation! Keep up the great work."

        elif score >= 70:
            feedback = "Good effort! A little more practice will improve your accuracy."

        else:
            feedback = "Needs improvement. Try speaking more slowly and clearly."

        result = {
            "target": target,
            "spoken": spoken,
            "score": score,
            "feedback": feedback
        }

        save_result(
            target,
            spoken,
            score
        )

    return render_template(
        "index.html",
        result=result
    )

@app.route("/history")
def history():

    records = get_results()

    return render_template(
        "history.html",
        records=records
    )


if __name__ == "__main__":
    app.run(debug=True)