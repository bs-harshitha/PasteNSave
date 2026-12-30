"""Main logic
User pastes a video URL in the frontend.
JavaScript sends the URL and selected format to Flask.
Flask validates the URL.
Flask creates a temporary folder.
yt-dlp downloads the video or audio.
FFmpeg converts audio to MP3 if requested.
Flask reads the downloaded file.
Flask sends it to the browser.
The temporary folder is deleted."""

import io # help use to with data in memory
import os
import re
import tempfile # creeate temporyary folder 
from pathlib import Path # use to work with file path
from urllib.parse import quote# used to encode special characterin filename
from flask import Flask, render_template,request, send_file, jsonify
import yt_dlp

app =Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html") # when enter in to the website show index.html page

@ app.post("/download")
def download():
    data = request.get_json(silent =True) or {}
    url = data.get("url","").strip()
    if not url.startswith(("http://","https://")):
        return jsonify(error="Paste a full link..."), 400
    with tempfile.TemporaryDirectory() as folder:
        opts = {
            "outtmpl": str(Path(folder) / "%(title).60s [%(id)s].%(ext)s"),
            "noplaylist": True,
            "no_color": True,
        }
        if data.get("type")=="audio":
            opts["format"]="bestaudio/best"
            opts["postprocessors"] = [{"key":"FFmpegExtractAudio",
            "preferredcodec":"mp3"}]
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
            downloads = (info or {}).get("requested_downloads")
            if not downloads and (info or {}).get("entries"):
                first_entry = next((entry for entry in info["entries"] if entry), None)
                downloads = (first_entry or {}).get("requested_downloads")
            if downloads:
                path = Path(downloads[0]["filepath"])
            else:
                files = [p for p in Path(folder).iterdir() if p.is_file()]
                if not files:
                    raise RuntimeError("No file was downloaded.")
                path = files[0]
            content = io.BytesIO(path.read_bytes())# read video into memory
        except Exception as e:
            app.logger.exception("Download failed")
            msg = re.sub(r"\x1b\[[0-9;]*m", "", str(e)).strip()
            return jsonify(error=f"Could not download this link: {msg}"), 422
    response = send_file(content, as_attachment=True, download_name=path.name)
    response.headers["X-Filename"] = quote(path.name)
    return response
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))





