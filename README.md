<a id="readme-top"></a>

[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]

<br />
<div align="center">
  <h3 align="center">Readifine</h3>

  <p align="center">
    Credibility signals and source cross-checking for Vietnamese news, built with Streamlit, Hugging Face models and Gemini.
    <br />
    <a href="https://github.com/khgngx/Readifine"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="https://github.com/khgngx/Readifine/issues/new?labels=bug">Report Bug</a>
    &middot;
    <a href="https://github.com/khgngx/Readifine/issues/new?labels=enhancement">Request Feature</a>
  </p>
</div>

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
        <li><a href="#project-structure">Project Structure</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#evaluation">Evaluation</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#collaborators">Collaborators</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

## About The Project

**Readifine** reads a Vietnamese news article from a URL or pasted text, scores the trust signals inside the article, and checks its main claims against outside sources.

> **Note:** Readifine reports a *credibility signal score* with an explanation for each criterion. It does not state that an article is "X% true or fake".

### Features

* **Flow 1, internal checks (runs locally):** headline and body consistency (NLI), source attribution and named entities (NER), sensational language, and how specific the numbers and dates are.
* **Flow 2, source cross-checking:** Gemini extracts claims, finds related articles with Google Search Grounding, and labels each claim `supported`, `contradicted` or `not_mentioned`.
* **Open-source verifier:** `bge-m3` retrieval, `bge-reranker-v2-m3` reranking and NLI, shown next to the Gemini verdicts.
* **Landing page + Scientific Workbench:** purple landing page (mascot, glass badges, hover and idle animations) and a 4-tab workbench: radar and weighted score, paragraph-level NLI, inline NER and clickbait highlighting, and a Text Representation lab (BoW, N-grams, TF-IDF, cosine VSM vs NLI, t-SNE/PCA) that maps the course syllabus onto the pipeline.
* **One-click demo articles** and landing-page URL hand-off (`?mode=app&url=...`).
* **Fine-tuning notebooks** for ViFactCheck, ReINTEL and PhoNER on Colab, with prepared datasets in `data/processed/`.
* Fallback to other Gemini models and to Bing / Google News RSS when a request fails.
* On-disk cache and recent analysis history.

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

### Built With

* [![Python][Python-shield]][Python-url]
* [![Streamlit][Streamlit-shield]][Streamlit-url]
* [![Hugging Face][HF-shield]][HF-url]
* [![PyTorch][Torch-shield]][Torch-url]
* [![Gemini][Gemini-shield]][Gemini-url]

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

### Project Structure

```txt
.
├── app.py                  # Streamlit UI (landing + workbench)
├── web/index.html          # standalone landing page
├── readifine/
│   ├── landing.py          # landing page HTML/CSS (liquid glass, animations)
│   ├── ui_views.py         # workbench tabs, charts, highlighter
│   ├── demo_presets.py     # one-click demo articles
│   ├── assets/app_icon.png # mascot icon
│   ├── extractor.py        # article extraction from URL or text
│   ├── logic_check/        # Flow 1: NLI, NER, heuristics, scoring
│   └── cross_check/        # Flow 2: claims, search, verifiers, cache
├── scripts/                # data preparation, evaluation, model download
├── notebooks/              # pipeline demo and Colab fine-tuning
├── reports/                # evaluation results and code reviews
├── data/                   # dataset notes (generated parquet files are not committed)
├── docs/                   # roadmap and agent brief
└── tests/
```

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Getting Started

### Prerequisites

* [uv](https://docs.astral.sh/uv/) and Python 3.12
* A [Gemini API key](https://aistudio.google.com/apikey) for Flow 2

### Installation

```sh
git clone https://github.com/khgngx/Readifine.git
cd Readifine
uv sync
cp .env.example .env
```

Set your key in `.env` (never in `.env.example`, which is committed):

```env
GEMINI_API_KEY=your-key
```

Optionally download the NLI and NER models ahead of the first run:

```sh
uv run python scripts/download_models.py
```

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Usage

### Run the app

```sh
uv run streamlit run app.py
```

Paste an article URL or its text, then read the two flows side by side.

### Tests and lint

```sh
uv run pytest -q
uv run ruff check .
```

### Notebooks

| Notebook | Purpose |
|---|---|
| [01 Pipeline demo](notebooks/01_pipeline_demo.ipynb) | Chains the Hugging Face models and shows their code |
| [02 Fact-check fine-tuning](notebooks/02_finetune_factcheck.ipynb) | mDeBERTa on ViFactCheck and ViNLI |
| [03 ReINTEL fine-tuning](notebooks/03_finetune_reintel.ipynb) | ViSoBERT reliable / unreliable classifier |
| [04 NER fine-tuning](notebooks/04_finetune_ner.ipynb) | Optional NER experiment on PhoNER_COVID19 |

Each one opens in Colab, for example [notebook 02](https://colab.research.google.com/github/khgngx/Readifine/blob/main/notebooks/02_finetune_factcheck.ipynb).

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Evaluation

Prepare the datasets, then score any Hugging Face NLI model or Gemini:

```sh
uv run python scripts/prepare_data.py
uv run python scripts/evaluate.py --model <hf_id|gemini> --data data/processed/vifactcheck_test.parquet --out reports/<name>.json
```

Zero-shot baselines on the same 200 samples of the ViFactCheck test set:

| Model | Accuracy | Macro-F1 |
|---|---|---|
| `gemini-2.5-flash` | 0.860 | 0.855 |
| mDeBERTa-v3 XNLI (not fine-tuned) | 0.790 | 0.791 |

On the full test set (1,447 samples) the zero-shot mDeBERTa scores 0.782 accuracy and 0.783 macro-F1. See [reports/](reports/).

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Roadmap

- [x] Two-flow Streamlit app
- [x] Open-source claim verifier and evaluation script
- [x] Data preparation and fine-tuning notebooks
- [x] Zero-shot baselines
- [x] Landing page and scientific workbench UI
- [x] Text Representation lab tied to the NLP syllabus
- [ ] Evaluate the fine-tuned fact-checking model
- [ ] Use the ReINTEL classifier in Flow 1

See the [roadmap](docs/ROADMAP.md) and the [open issues](https://github.com/khgngx/Readifine/issues).

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Contributing

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'feat: add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

Please respect each news site's `robots.txt` and terms of use, and only show short excerpts with a link to the original article.

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## License

No explicit license file is currently included in this repository. Contact the author for usage permissions.

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Contact

Nguyen Van Khang - [@khgngx](https://github.com/khgngx)

Project Link: [https://github.com/khgngx/Readifine](https://github.com/khgngx/Readifine)

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Collaborators

<p>
  <a href="https://github.com/khgngx"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/khgngx-dark.png"><img src=".github/assets/khgngx-light.png" width="140" alt="Khang (@khgngx)"></picture></a>&nbsp;&nbsp;&nbsp;<a href="https://antigravity.google/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/anti-dark.png"><img src=".github/assets/anti-light.png" width="140" alt="Anti (Antigravity)"></picture></a>&nbsp;&nbsp;&nbsp;<a href="https://claude.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/claude-dark.png"><img src=".github/assets/claude-light.png" width="140" alt="Claude (Claude Code)"></picture></a>
</p>

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

## Acknowledgments

* Datasets: ViFactCheck, ViNLI, XNLI, ViWikiFC, ReINTEL, PhoNER_COVID19
* [Hugging Face](https://huggingface.co/)
* [Best-README-Template](https://github.com/othneildrew/Best-README-Template)

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

[forks-shield]: https://img.shields.io/github/forks/khgngx/Readifine.svg?style=for-the-badge
[forks-url]: https://github.com/khgngx/Readifine/network/members
[stars-shield]: https://img.shields.io/github/stars/khgngx/Readifine.svg?style=for-the-badge
[stars-url]: https://github.com/khgngx/Readifine/stargazers
[issues-shield]: https://img.shields.io/github/issues/khgngx/Readifine.svg?style=for-the-badge
[issues-url]: https://github.com/khgngx/Readifine/issues
[Python-shield]: https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white
[Python-url]: https://www.python.org/
[Streamlit-shield]: https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white
[Streamlit-url]: https://streamlit.io/
[HF-shield]: https://img.shields.io/badge/Hugging_Face-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black
[HF-url]: https://huggingface.co/
[Torch-shield]: https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white
[Torch-url]: https://pytorch.org/
[Gemini-shield]: https://img.shields.io/badge/Gemini_API-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white
[Gemini-url]: https://ai.google.dev/
