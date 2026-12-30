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
from flask import Flask, Response, render_template,request, send_file, jsonify
import yt_dlp

app =Flask(__name__)

MAX_FILESIZE = 100 * 1024 * 1024  # 100 MB


def _friendly_error(exc: Exception) -> str:
    msg = re.sub(r"\x1b\[[0-9;]*m", "", str(exc)).strip().lower()
    if any(k in msg for k in ("sign in to confirm", "not a bot", "login required", "cookies")):
        return "This site requires sign-in or blocks cloud servers. Try another public media link, or run PasteNSave locally."
    if any(k in msg for k in ("private video", "video unavailable", "unavailable")):
        return "This media is private or unavailable. Make sure the link is public."
    if "unsupported url" in msg:
        return "This link is not supported. Please paste a direct media link or a supported public video/audio URL."
    if any(k in msg for k in ("ffmpeg", "ffprobe")):
        return "Audio conversion is unavailable on this server right now. Try downloading as Video instead."
    if any(k in msg for k in ("too large", "no file was downloaded")):
        return "This file could not be downloaded (it may exceed the 100 MB limit or have no downloadable format)."
    return "Could not download this link. Please check that the URL is public and supported."

@app.get("/")
def home():
    return render_template("index.html") # when enter in to the website show index.html page

@app.get("/robots.txt")
def robots_txt():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Sitemap: https://pastensave.onrender.com/sitemap.xml\n"
    )
    return Response(body, mimetype="text/plain")

@app.get("/sitemap.xml")
def sitemap_xml():
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        "    <loc>https://pastensave.onrender.com/</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    return Response(body, mimetype="application/xml")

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
            "max_filesize": MAX_FILESIZE,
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
            if path.stat().st_size > MAX_FILESIZE:
                raise RuntimeError("File is too large.")
            content = io.BytesIO(path.read_bytes())# read video into memory
        except Exception as e:
            app.logger.exception("Download failed")
            return jsonify(error=_friendly_error(e)), 422
    response = send_file(content, as_attachment=True, download_name=path.name)
    response.headers["X-Filename"] = quote(path.name)
    return response
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))





