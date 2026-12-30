# PasteNSave

PasteNSave lets you download all kinds of media links—videos, music, clips, and audio—straight to your device in seconds. Just paste a link, choose Video or MP3, and save.

## Features

- **All Kinds of Media Links**: Supports public video and audio URLs across a wide range of platforms via `yt-dlp`.
- **Video & MP3 Audio**: Download the full video file or extract audio directly to MP3 using FFmpeg.
- **No Server Storage**: Downloads are processed inside temporary folders that are automatically deleted after the file is sent to your browser.
- **Responsive Light & Dark UI**: Clean, lightweight interface that automatically adapts to your system theme.

## Tech Stack

- **Backend**: Python, Flask, `yt-dlp`, FFmpeg
- **Frontend**: HTML, CSS, Vanilla JavaScript

## Project Structure

```text
PasteNSave/
├── app.py
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Prerequisites

- **Python 3.10+**
- **FFmpeg** installed and available on your `PATH` (required for MP3 extraction and merging video/audio streams)
- **Deno** (recommended) for JavaScript runtime support with recent `yt-dlp` versions on YouTube

## Run Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/bs-harshitha/PasteNSave.git
   cd PasteNSave
   ```
2. Install dependencies:
   ```bash
   pip install flask yt-dlp
   ```
3. Start the Flask server:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser, paste a media link, choose **Video** or **MP3 audio**, and click **Download**.

## Disclaimer

Download only your own content or content you have permission to save.
