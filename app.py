"""
Report Builder dashboard – web UI to generate DDR-style PDF reports.
"""
import os
import shutil
import uuid
from pathlib import Path

from flask import Flask, render_template, request, send_file, jsonify

from build_report import build_report

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB max per upload
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "generated"
ALLOWED_EXT = {".pdf"}

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


def _allowed(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXT


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    """Generate report from uploaded files or from project default files."""
    use_project_files = request.form.get("use_project_files") == "true"

    if use_project_files:
        ddr_path = BASE_DIR / "Main DDR.pdf"
        sample_path = BASE_DIR / "Sample Report.pdf"
        thermal_path = BASE_DIR / "Thermal Images.pdf"
        for name, p in [("Main DDR", ddr_path), ("Sample Report", sample_path), ("Thermal Images", thermal_path)]:
            if not p.exists():
                return jsonify({"ok": False, "error": f"Project file not found: {name} ({p.name})"}), 400
        run_id = "project"
    else:
        ddr_file = request.files.get("ddr_file")
        sample_file = request.files.get("sample_file")
        thermal_file = request.files.get("thermal_file")
        if not all([ddr_file, sample_file, thermal_file]):
            return jsonify({"ok": False, "error": "Please upload all three PDFs: DDR, Sample Report, Thermal Images."}), 400
        if not all(_allowed(f.filename) for f in [ddr_file, sample_file, thermal_file]):
            return jsonify({"ok": False, "error": "All files must be PDFs."}), 400

        run_id = str(uuid.uuid4())[:8]
        run_dir = UPLOAD_DIR / run_id
        run_dir.mkdir(exist_ok=True)
        ddr_path = run_dir / "Main_DDR.pdf"
        sample_path = run_dir / "Sample_Report.pdf"
        thermal_path = run_dir / "Thermal_Images.pdf"
        ddr_file.save(str(ddr_path))
        sample_file.save(str(sample_path))
        thermal_file.save(str(thermal_path))

    output_name = f"Final_Report_{run_id}.pdf"
    output_path = OUTPUT_DIR / output_name
    try:
        build_report(ddr_path, sample_path, thermal_path, output_path)
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

    return jsonify({"ok": True, "download_id": run_id, "filename": output_name})


@app.route("/api/download/<download_id>")
def download(download_id):
    """Serve the generated PDF. download_id is 'project' or the run_id."""
    if download_id == "project":
        filename = "Final_Report_project.pdf"
    else:
        filename = f"Final_Report_{download_id}.pdf"
    path = OUTPUT_DIR / filename
    if not path.exists():
        return jsonify({"error": "Report not found"}), 404
    return send_file(path, as_attachment=True, download_name=filename)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
