# rembg-studio

**rembg-studio: browser and self-hosted rembg for passport photos.** A free, self-hostable passport and visa photo tool. Frame your photo to official sizes such as 2×2 in (51×51 mm) and 35×45 mm, remove the background in your browser or on your own server with Python rembg, and export print-ready JPG or PNG files at 300 or 600 DPI.

![Passport photo editor](docs/screenshot.png)

> Add a screenshot at `docs/screenshot.png`, or delete this line.

## Features

- **Automatic face framing:** detects the face and head, then sets head size, eye line and crown position for the chosen country.
- **Compliance checks with warnings:** shows head height, eye height, face centring, crown and chin position, and head width. Warnings never block a download.
- **Official size presets:** USA 2×2 in, India passport (35×45 mm), India visa / OCI (2×2 in), Schengen / EU, United Kingdom, Australia, Japan, Canada (50×70 mm), China visa (33×48 mm), and custom dimensions.
- **Three background-removal engines:**
  - **On-device AI** in the browser. Photos never leave your computer.
  - **Python rembg** on your own server, with BiRefNet Portrait, ISNet or U2Net.
  - **remove.bg API** if you add your own API key.
- **Background colours:** white, light grey, light blue, any custom colour, or transparent PNG.
- **Fine manual control:** zoom, pan, fine rotation, head height, horizontal and vertical offset, brightness and contrast, auto tone, keep and erase brushes, and edge feathering.
- **Batch mode:** process many photos at once, edit one photo or all of them, and download everything as a ZIP.
- **Print sheets:** 4×6 in, 5×7 in and A4 layouts with crop marks.
- **Light and dark themes**, with your choice remembered.
- **Simple and Advanced views:** the default view shows only the essential controls.

## Quick start with Docker

Requires Docker with the Compose plugin.

```bash
git clone https://github.com/<your-username>/rembg-studio.git
cd rembg-studio
cp .env.example .env
docker compose up -d --build
```

Open **http://localhost:8000** in your browser.

- Logs: `docker compose logs -f`
- Stop: `docker compose down`

## Run without Docker

Requires Python 3.12 or 3.13.

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python app.py                     # development server on http://127.0.0.1:8000
```

For a production-style server:

```bash
gunicorn -w 1 --threads 4 -t 300 -b 0.0.0.0:8000 --access-logfile - app:app
```

## Background-removal engines

| Engine | Where it runs | Photo leaves your device? | Notes |
| --- | --- | --- | --- |
| On-device AI | Browser | No | Downloads a model on first use. |
| Python rembg | Your server | Yes, to your server only | Choose the model in the Cut-out section. Models download on first use. |
| remove.bg | remove.bg API | Yes, to remove.bg | Needs your own API key. |

Select the engine in the **Cut-out** section. Background removal starts only when you click **Remove background**. Changing the engine or model does not start it automatically.

## Configuration

All server settings live in `.env`. Copy `.env.example` to start.

| Setting | Default | Purpose |
| --- | --- | --- |
| `PORT` | `8000` | Port the app listens on inside the server or container |
| `HOST_PORT` | `8000` | Docker only: port on your computer |
| `WORKERS` | `1` | Gunicorn worker processes. Keep at `1` so models load once. |
| `THREADS` | `4` | Gunicorn threads per worker |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `MAX_UPLOAD_MB` | `15` | Largest accepted upload, in megabytes |
| `MAX_IMAGE_PIXELS` | `40000000` | Largest accepted image, in total pixels |
| `REMBG_MODELS` | `birefnet-portrait,isnet-general-use,u2net` | Models offered in the Python rembg engine. The first one is the default. |
| `U2NET_HOME` | `./models` | Where rembg stores downloaded models |

## Hosting on your own server or domain

1. Run the app with Docker on a Linux server.
2. Put a reverse proxy with HTTPS in front of it, such as Caddy or nginx.
3. Set the proxy's upload limit to at least `MAX_UPLOAD_MB`.
4. Point your domain at the server.

The app needs an internet connection on first use to download face-detection and segmentation models from public CDNs.

## Troubleshooting

- **Python rembg prints nothing in the logs:** make sure the engine is set to *Python rembg*, then click **Remove background**. Each request should log a line like `remove-bg request: model=…`.
- **Models are slow the first time:** rembg and browser models download once and are then cached in `./models` or in the browser.
- **Background removal fails:** check the server log with `docker compose logs -f`. Browser-side errors appear in the browser console (F12).

## Privacy

- With **On-device AI**, face detection and background removal run in your browser. Photos are not uploaded.
- With **Python rembg**, the photo is sent to the server you run. The app does not store it.
- With **remove.bg**, the photo is sent to remove.bg.

## Project structure

```
rembg-studio/
├── app.py              Flask server: serves the page, config and rembg API
├── static/index.html   Single-page front end
├── requirements.txt    Python dependencies (pinned)
├── .env.example        Settings template
├── Dockerfile          Container image (gunicorn)
├── docker-compose.yml  One-command deployment
└── models/             Created on first run for rembg model files
```

## Contributing

Issues and pull requests are welcome. Please describe the country or size rule you want changed, with a link to the official source.

## Disclaimer

This tool helps you prepare photos to common size and framing rules. Always check the current requirements of the authority that will receive your photo. The authority makes the final decision.

## License

MIT. See [LICENSE](LICENSE).

## Keywords

rembg-studio, rembg, passport photo maker, visa photo tool, biometric photo, 2x2 photo, 35x45 mm passport photo, India passport photo, Schengen photo, UK passport photo, background remover, rembg, self-hosted photo editor, free passport photo
