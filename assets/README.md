# Visual assets

| File | Use | Size |
| --- | --- | --- |
| `banner-github.png` | README banner | 1280×320 (@2x) |
| `linkedin/carousel-conceptbrief-ma.pdf` | LinkedIn carousel v2, built on real demo screenshots (upload as a document) | 8 pages, 1080×1350 |
| `screenshots/` | Real screenshots of `app/gradio_app.py` (3 example reports, plus one with the glossary off) | 1440 wide (@2x) |
| `linkedin/carousel-01..08.png` | Same slides as images | 1080×1350 (@2x) |
| `linkedin/cover-linkedin.png` | Post / link image | 1200×627 (@2x) |
| `linkedin/banner-linkedin-profile.png` | LinkedIn profile banner | 1584×396 (@2x) |

Regenerate: run the app, then `python assets/src/screenshot_demo.py` (Playwright), then `python assets/src/carousel_v2.py OUT SHOTS`. Banners: `python assets/src/build_visuals.py /tmp/out` (needs Google Chrome, Inter, JetBrains Mono and Noto Sans Arabic fonts).
Results shown come from `results/01_sonar_darija_check.json`. Slide 6 is a preview of the target output, labelled as such.
