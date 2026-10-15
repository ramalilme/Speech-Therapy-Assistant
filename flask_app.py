import os

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

from database import save_result, get_results, get_dashboard_stats
from phoneme_analysis import (
    compare_phonemes,
    generate_phoneme_feedback,
)
from scoring import calculate_score
from whisper_asr import transcribe


# --------------------------------------------------
# Flask application configuration
# --------------------------------------------------

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Maximum upload size: 16 MB
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

# Create the uploads directory if it does not exist.
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# --------------------------------------------------
# Home page and pronunciation practice
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def home():
    result = None

    if request.method == "POST":

        # Retrieve submitted form values.
        target = request.form.get("target", "")
        audio = request.files.get("audio")

        # Validate the selected practice word.
        valid_targets = {"Apple", "Banana", "Therapy"}

        if target not in valid_targets:
            return "Invalid target word selected.", 400

        # Validate the uploaded audio file.
        if audio is None or not audio.filename:
            return "Please upload an audio file.", 400

        # Sanitize the uploaded filename.
        filename = secure_filename(audio.filename)

        if not filename:
            return "Invalid audio filename.", 400

        # Save the uploaded audio.
        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename,
        )

        try:
            audio.save(filepath)

            # Step 1: Transcribe the uploaded audio.
            spoken = transcribe(filepath)

            # Step 2: Calculate transcription similarity.
            score = calculate_score(target, spoken)

            # Step 3: Compare phonemes using the existing module.
            target_phonemes, spoken_phonemes, mistakes = (
                compare_phonemes(target, spoken)
            )

            # Step 4: Generate phoneme-related feedback.
            phoneme_feedback = generate_phoneme_feedback(mistakes)

            # Step 5: Generate general feedback.
            if score >= 90:
                feedback = "Excellent transcription match!!"

            elif score >= 70:
                feedback = (
                    "Good transcription match. "
                    "Review the target word and try again."
                )

            else:
                feedback = (
                    "The transcription differs from the target. "
                    "Try recording again."
                )

            # Step 6: Prepare the result for the template.
            result = {
                "target": target,
                "spoken": spoken,
                "score": score,
                "feedback": feedback,
                "phoneme_feedback": phoneme_feedback,
            }

            # Step 7: Save the result to the database.
            save_result(target, spoken, score)

        except Exception:
            app.logger.exception("Audio processing failed")

            return (
                "Audio processing failed. Please try again.",
                500,
            )

    return render_template("index.html", result=result)


# --------------------------------------------------
# History page
# --------------------------------------------------

@app.route("/history")
def history():
    records = get_results()

    return render_template(
        "history.html",
        records=records,
    )


# --------------------------------------------------
# Progress dashboard
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():
    summary, word_stats, recent_results, chart_results = (
        get_dashboard_stats()
    )

    return render_template(
        "dashboard.html",
        summary=summary,
        word_stats=word_stats,
        recent_results=recent_results,
        chart_results=chart_results,
    )


# --------------------------------------------------
# Handle invalid routes
# --------------------------------------------------

@app.errorhandler(404)
def page_not_found(_error):
    return "Page not found.", 404


# --------------------------------------------------
# Handle files that exceed the upload limit
# --------------------------------------------------

@app.errorhandler(413)
def request_entity_too_large(_error):
    return (
        "Uploaded file is too large. Maximum size is 16 MB.",
        413,
    )


# --------------------------------------------------
# Run the application
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)