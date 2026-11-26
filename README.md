# YouTube Clipper

Pipeline for a YouTube clipping channel: pull source videos, cut clips, publish.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

FFmpeg must be installed (`brew install ffmpeg` on macOS) so yt-dlp can merge and cut video.

## Step 1: download (yt-dlp)

```bash
# whole video
python -m clipper.download "https://www.youtube.com/watch?v=VIDEO_ID"

# only a section (faster: downloads just that part)
python -m clipper.download "https://www.youtube.com/watch?v=VIDEO_ID" --start 1:30 --end 2:15
```

Files land in `downloads/` with a matching `.info.json` (title, channel, duration...) for later steps.
