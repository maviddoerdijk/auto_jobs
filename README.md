<div align="center">

# 🤖 auto_jobs

**TODO: one or two sentences, written by me, about what this repo does.**

![GitHub Actions](https://img.shields.io/badge/runs_on-GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Vibe-coded](https://img.shields.io/badge/partly-vibe--coded-ff69b4?style=for-the-badge)

</div>

## Jobs

| | Job | What it does | Runs |
|---|---|---|---|
| 📰 | [Newsletters](newsletters/) | Sends new columns to my e-reader | Saturday, 23:07 |

### 📰 Newsletters

Checks websites for new columns and puts them on my Kobo, through Instapaper.

```mermaid
flowchart LR
    A[🌐 Website] --> B[⚙️ GitHub Action] --> C[📥 Instapaper] --> D[📖 Kobo]
```

**Sources:** [Youp van 't Hek](https://youp.nl/columns)

**Log:** [`log.csv`](newsletters/log.csv) shows when each column was first seen and sent. An hourly check on Saturdays keeps track of when new columns appear.

**Setup:** link a Kobo to Instapaper, then add `INSTAPAPER_USERNAME` and `INSTAPAPER_PASSWORD` as repository secrets. To add a source, extend `SOURCES` in [`send.py`](newsletters/send.py).

---

<sub>Some parts of this repo are vibe-coded.</sub>
