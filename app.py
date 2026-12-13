import json
import os
import uuid
import sqlite3

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file
)

from werkzeug.utils import secure_filename

from config import Config

from services.report_service import generate_report

from database.database import (
    initialize_database,
    save_analysis,
    get_analysis,
    get_all_analyses
)

from services.pdf_service import extract_text_from_pdf
from services.ats_service import calculate_ats_score
from services.ai_service import analyze_resume


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

app = Flask(__name__)

app.config.from_object(Config)

# Maximum upload size: 5 MB
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

try:

    initialize_database()

except Exception as error:

    app.logger.exception(
        "Database initialization failed"
    )


# ============================================================
# DATABASE MIGRATION
# ============================================================

def update_database_schema():

    connection = sqlite3.connect(
        Config.DATABASE_PATH
    )

    cursor = connection.cursor()

    cursor.execute(
        "PRAGMA table_info(analyses)"
    )

    columns = {
        row[1]
        for row in cursor.fetchall()
    }

    if "job_match_percentage" not in columns:

        cursor.execute(
            """
            ALTER TABLE analyses
            ADD COLUMN job_match_percentage INTEGER
            DEFAULT 0
            """
        )

    connection.commit()

    connection.close()


try:

    update_database_schema()

except Exception as error:

    app.logger.exception(
        "Database schema update failed"
    )


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def allowed_file(filename):
    """
    Check whether the uploaded file has an allowed extension.
    """

    if not filename or "." not in filename:

        return False

    extension = filename.rsplit(
        ".",
        1
    )[1].lower()

    return extension in app.config.get(
        "ALLOWED_EXTENSIONS",
        {"pdf"}
    )


def create_unique_filename(original_filename):
    """
    Create a safe and unique filename.
    """

    safe_filename = secure_filename(
        original_filename
    )

    unique_id = uuid.uuid4().hex

    return f"{unique_id}_{safe_filename}"


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def home():
    """
    Display the ResumeAI Pro dashboard.
    """

    return render_template(
        "index.html"
    )


# ============================================================
# RESUME ANALYSIS
# ============================================================

@app.route(
    "/analyze",
    methods=["POST"]
)
def analyze():
    """
    Upload and analyze a resume.
    """

    upload_path = None

    try:

        # ====================================================
        # GET FORM DATA
        # ====================================================

        resume = request.files.get(
            "resume"
        )

        job_description = request.form.get(
            "job_description",
            ""
        ).strip()


        # ====================================================
        # VALIDATE JOB DESCRIPTION
        # ====================================================

        if not job_description:

            return render_template(
                "index.html",
                error_message=(
                    "Please enter a job description "
                    "before analyzing."
                )
            ), 400


        # ====================================================
        # VALIDATE RESUME
        # ====================================================

        if resume is None:

            return render_template(
                "index.html",
                error_message=(
                    "Please upload your resume PDF "
                    "before analyzing."
                )
            ), 400


        # ====================================================
        # CHECK FILE NAME
        # ====================================================

        if not resume.filename:

            return render_template(
                "index.html",
                error_message=(
                    "Please select a PDF resume "
                    "before analyzing."
                )
            ), 400


        # ====================================================
        # CHECK FILE TYPE
        # ====================================================

        if not allowed_file(
            resume.filename
        ):

            return render_template(
                "index.html",
                error_message=(
                    "Only PDF files are supported. "
                    "Please upload a PDF resume."
                )
            ), 400


        # ====================================================
        # PREPARE UPLOAD DIRECTORY
        # ====================================================

        upload_folder = app.config.get(
            "UPLOAD_FOLDER",
            "uploads"
        )

        os.makedirs(
            upload_folder,
            exist_ok=True
        )


        # ====================================================
        # CREATE SAFE UNIQUE FILE
        # ====================================================

        original_filename = secure_filename(
            resume.filename
        )

        unique_filename = create_unique_filename(
            original_filename
        )

        upload_path = os.path.join(
            upload_folder,
            unique_filename
        )


        # ====================================================
        # SAVE PDF
        # ====================================================

        resume.save(
            upload_path
        )


        # ====================================================
        # EXTRACT TEXT FROM PDF
        # ====================================================

        resume_text = extract_text_from_pdf(
            upload_path
        )

        if not resume_text:

            raise ValueError(
                "No readable text was found in the PDF. "
                "Please upload a text-based PDF."
            )


        # ====================================================
        # CALCULATE ATS SCORE
        # ====================================================

        ats_score = calculate_ats_score(
            resume_text,
            job_description
        )


        # ====================================================
        # VALIDATE ATS SCORE
        # ====================================================

        try:

            ats_score = int(
                ats_score
            )

        except (
            TypeError,
            ValueError
        ):

            ats_score = 0


        ats_score = max(
            0,
            min(
                100,
                ats_score
            )
        )


        # ====================================================
        # GEMINI AI ANALYSIS
        # ====================================================

        ai_result = analyze_resume(
            resume_text,
            job_description
        )


        # ====================================================
        # VALIDATE AI RESULT
        # ====================================================

        if not isinstance(
            ai_result,
            dict
        ):

            raise ValueError(
                "Gemini returned an invalid analysis format."
            )


        # ====================================================
        # GET JOB MATCH SCORE
        # ====================================================

        job_match = ai_result.get(
            "job_match_percentage",
            0
        )


        # ====================================================
        # VALIDATE JOB MATCH SCORE
        # ====================================================

        try:

            job_match = int(
                job_match
            )

        except (
            TypeError,
            ValueError
        ):

            job_match = 0


        job_match = max(
            0,
            min(
                100,
                job_match
            )
        )


        # ====================================================
        # ADD SCORES TO AI RESULT
        # ====================================================

        ai_result["ats_score"] = ats_score

        ai_result[
            "job_match_percentage"
        ] = job_match


        # ====================================================
        # SAVE ANALYSIS TO DATABASE
        # ====================================================

        analysis_json = json.dumps(
            ai_result,
            ensure_ascii=False
        )


        analysis_id = save_analysis(
            filename=original_filename,
            ats_score=ats_score,
            job_match_percentage=job_match,
            analysis=analysis_json
        )


        # ====================================================
        # DISPLAY RESULT PAGE
        # ====================================================

        return render_template(
            "result.html",
            result=ai_result,
            filename=original_filename,
            analysis_id=analysis_id
        )


    # ========================================================
    # EXPECTED APPLICATION ERRORS
    # ========================================================

    except ValueError as error:

        app.logger.exception(
            "Resume validation error"
        )

        return render_template(
            "index.html",
            error_message=str(error)
        ), 400


    # ========================================================
    # GEMINI / API / GENERAL ERRORS
    # ========================================================

    except Exception as error:

        app.logger.exception(
            "Resume analysis failed"
        )

        return f"""
        <!DOCTYPE html>

        <html lang="en">

        <head>

            <meta charset="UTF-8">

            <meta
                name="viewport"
                content="width=device-width, initial-scale=1.0"
            >

            <title>
                Analysis Error · ResumeAI Pro
            </title>

            <style>

                body {{
                    margin: 0;
                    padding: 40px;
                    background: #f7f7f8;
                    font-family: Arial, sans-serif;
                    color: #222;
                }}

                .error-box {{
                    max-width: 900px;
                    margin: 40px auto;
                    background: white;
                    border-radius: 16px;
                    padding: 32px;
                    box-shadow:
                        0 10px 40px
                        rgba(0, 0, 0, 0.08);
                }}

                h1 {{
                    color: #b42318;
                    margin-top: 0;
                }}

                .message {{
                    background: #fff1f0;
                    border: 1px solid #ffccc7;
                    padding: 20px;
                    border-radius: 10px;
                    white-space: pre-wrap;
                    overflow-wrap: break-word;
                }}

                .back {{
                    display: inline-block;
                    margin-top: 20px;
                    padding: 12px 18px;
                    background: #5b4bdb;
                    color: white;
                    text-decoration: none;
                    border-radius: 8px;
                    font-weight: bold;
                }}

            </style>

        </head>

        <body>

            <div class="error-box">

                <h1>
                    Resume Analysis Failed
                </h1>

                <p>
                    Something went wrong while analyzing
                    your resume.
                </p>

                <div class="message">
{str(error)}
                </div>

                <a
                    class="back"
                    href="/"
                >
                    ← Back to Analyzer
                </a>

            </div>

        </body>

        </html>
        """, 500


    # ========================================================
    # ALWAYS DELETE TEMPORARY RESUME
    # ========================================================

    finally:

        if (
            upload_path
            and os.path.exists(upload_path)
        ):

            try:

                os.remove(
                    upload_path
                )

            except OSError:

                app.logger.warning(
                    "Could not delete temporary file: %s",
                    upload_path
                )


# ============================================================
# ANALYSIS HISTORY
# ============================================================

@app.route("/history")
def history():
    """
    Display previous resume analyses.
    """

    try:

        analyses = get_all_analyses()

        return render_template(
            "history.html",
            analyses=analyses
        )

    except Exception as error:

        app.logger.exception(
            "Unable to load analysis history"
        )

        flash(
            "Unable to load analysis history.",
            "error"
        )

        return redirect(
            url_for("home")
        )


# ============================================================
# VIEW SAVED ANALYSIS
# ============================================================

@app.route(
    "/analysis/<int:analysis_id>"
)
def view_analysis(analysis_id):
    """
    Display a previously saved analysis.
    """

    try:

        analysis = get_analysis(
            analysis_id
        )

        if not analysis:

            flash(
                "Analysis not found.",
                "error"
            )

            return redirect(
                url_for("history")
            )


        # ====================================================
        # CONVERT STORED JSON TO DICTIONARY
        # ====================================================

        try:

            result = json.loads(
                analysis["analysis"]
            )

        except (
            json.JSONDecodeError,
            TypeError
        ):

            raise ValueError(
                "The saved analysis contains invalid data."
            )


        return render_template(
            "result.html",
            result=result,
            filename=analysis["filename"],
            analysis_id=analysis["id"]
        )


    except Exception as error:

        app.logger.exception(
            "Unable to load analysis"
        )

        flash(
            f"Unable to load analysis: {error}",
            "error"
        )

        return redirect(
            url_for("history")
        )


# ============================================================
# FILE TOO LARGE
# ============================================================

@app.errorhandler(413)
def file_too_large(error):
    """
    Handle files larger than MAX_CONTENT_LENGTH.
    """

    return render_template(
        "index.html",
        error_message=(
            "Resume file is too large. "
            "Maximum allowed size is 5 MB."
        )
    ), 413


# ============================================================
# PAGE NOT FOUND
# ============================================================

@app.errorhandler(404)
def page_not_found(error):
    """
    Handle invalid URLs.
    """

    return """
    <div style="
        font-family: Arial;
        max-width: 700px;
        margin: 100px auto;
        text-align: center;
    ">

        <h1>
            404
        </h1>

        <p>
            Page not found.
        </p>

        <a href="/">
            Go back to ResumeAI Pro
        </a>

    </div>
    """, 404


# ============================================================
# SERVER ERROR
# ============================================================

@app.errorhandler(500)
def internal_server_error(error):
    """
    Handle unexpected server errors.
    """

    app.logger.exception(
        "Internal server error"
    )

    return """
    <div style="
        font-family: Arial;
        max-width: 700px;
        margin: 100px auto;
        text-align: center;
    ">

        <h1>
            Something went wrong
        </h1>

        <p>
            Please try again.
        </p>

        <a href="/">
            Return to ResumeAI Pro
        </a>

    </div>
    """, 500


# ============================================================
# PDF REPORT
# ============================================================

@app.route(
    "/report/<int:analysis_id>"
)
def download_report(analysis_id):
    """
    Generate and download a PDF report.
    """

    try:

        analysis = get_analysis(
            analysis_id
        )

        if not analysis:

            flash(
                "Analysis not found.",
                "error"
            )

            return redirect(
                url_for("history")
            )


        # ====================================================
        # LOAD ANALYSIS
        # ====================================================

        result = json.loads(
            analysis["analysis"]
        )


        # ====================================================
        # REPORT DIRECTORY
        # ====================================================

        report_folder = os.path.join(
            app.root_path,
            "reports"
        )

        os.makedirs(
            report_folder,
            exist_ok=True
        )


        # ====================================================
        # REPORT FILE
        # ====================================================

        report_filename = (
            f"resume_analysis_"
            f"{analysis_id}.pdf"
        )

        report_path = os.path.join(
            report_folder,
            report_filename
        )


        # ====================================================
        # GENERATE REPORT
        # ====================================================

        generate_report(
            result=result,
            filename=analysis["filename"],
            output_path=report_path
        )


        # ====================================================
        # DOWNLOAD REPORT
        # ====================================================

        return send_file(
            report_path,
            as_attachment=True,
            download_name=report_filename,
            mimetype="application/pdf"
        )


    except Exception as error:

        app.logger.exception(
            "PDF report generation failed"
        )

        flash(
            f"Could not generate report: {error}",
            "error"
        )

        return redirect(
            url_for(
                "view_analysis",
                analysis_id=analysis_id
            )
        )


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )