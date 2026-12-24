<a id="readme-top"></a>

<br />
<div align="center">
  <a href="https://github.com/khgngx/Readifine">
    <img src=".github/assets/logo.png" alt="Readifine logo" width="120" height="120">
  </a>

  <h1 align="center">Readifine</h1>

  <p align="center">
    <b>Kiểm chứng tin tức tiếng Việt với bằng chứng đa nguồn mở.</b>
    <br />
    Credibility signals and real-time source cross-checking for Vietnamese news, built with Streamlit, Hugging Face models and Gemini.
    <br />
    <br />
    <a href="#getting-started"><strong>Get started »</strong></a>
    &middot;
    <a href="https://github.com/khgngx/Readifine/issues/new?labels=bug">Report Bug</a>
    &middot;
    <a href="https://github.com/khgngx/Readifine/issues/new?labels=enhancement">Request Feature</a>
  </p>

  <p align="center">
    <img src="https://img.shields.io/badge/Macro--F1-0.881-7C3AED?style=for-the-badge" alt="Macro-F1 0.881">
    <img src="https://img.shields.io/badge/Models-5_open--source-5B21B6?style=for-the-badge" alt="5 models">
    <img src="https://img.shields.io/badge/Flows-2-C084FC?style=for-the-badge" alt="2 flows">
    <img src="https://img.shields.io/badge/Colab-ready-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white" alt="Colab ready">
  </p>

  <img src=".github/assets/landing-preview.png" alt="Readifine landing page screenshot" width="760">
  <p align="center"><sub>Readifine Landing Page (live capture) — giao diện tím lavender đồng bộ với icon ứng dụng.</sub></p>
</div>

[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]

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

<a id="about-the-project"></a>

## About The Project / Giới thiệu

**Readifine** reads a Vietnamese news article from a URL or pasted text, scores the trust signals inside the article, and checks its main claims against outside sources.

**Readifine** đọc một bài báo tiếng Việt (từ URL hoặc văn bản dán vào), chấm các tín hiệu đáng tin cậy ngay trong bài và đối chiếu các nhận định chính với những nguồn bên ngoài.

> **Note / Lưu ý:** Readifine reports a *credibility signal score* with an explanation for each criterion. It does not state that an article is "X% true or fake". Readifine đưa ra *điểm tín hiệu tin cậy* kèm giải thích cho từng tiêu chí, không kết luận bài báo "đúng/sai X%".

### Features / Tính năng

| | Flow 1: Internal logic / Luồng 1: Logic nội tại | Flow 2: Real-time cross-check / Luồng 2: Đối chiếu 5 nguồn |
|---|---|---|
| **What it does / Chức năng** | Scores trust signals inside the article. Chấm tín hiệu tin cậy trong bài | Compares each claim with up to 5 related articles. So từng nhận định với tối đa 5 bài liên quan |
| **Signals** | Title vs content (NLI), entities and sources (NER), clickbait, numbers and dates | Gemini Grounding, `bge-m3` retrieval, `bge-reranker-v2-m3`, cross-encoder NLI |
| **Output / Kết quả** | Radar chart and weighted score. Biểu đồ radar và điểm tổng hợp | `supported` / `contradicted` / `not_mentioned` per claim |
| **Runs / Chạy ở** | Locally (chạy local) | Gemini API, with Bing / Google News RSS fallback |

* **Scientific Workbench (4 tabs):** radar and weighted score, paragraph-level NLI, inline NER and clickbait highlighting, and a Text Representation lab (BoW, N-grams, TF-IDF, cosine VSM vs NLI, t-SNE/PCA) that maps the course syllabus onto the pipeline.
* **Landing page** with idle and hover animations, and URL hand-off to the app (`?mode=app&url=...`).
* **3 one-click demo articles / 3 bài mẫu bấm là chạy**, on-disk cache and recent analysis history.
* **Fine-tuning notebooks** for ViFactCheck, ReINTEL and PhoNER on Colab, with prepared datasets in `data/processed/`.

### Pipeline / Quy trình

```mermaid
flowchart LR
    A[Article URL or text] --> B[Extractor]
    B --> C[Flow 1: NLI + NER + heuristics]
    B --> D[Flow 2: Claims -> Search -> bge-m3 -> Reranker -> NLI]
    C --> E[Credibility signal report]
    D --> E
```

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="built-with"></a>

### Built With / Công nghệ

* [![Python][Python-shield]][Python-url]
* [![Streamlit][Streamlit-shield]][Streamlit-url]
* [![Hugging Face][HF-shield]][HF-url]
* [![PyTorch][Torch-shield]][Torch-url]
* [![Gemini][Gemini-shield]][Gemini-url]

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="project-structure"></a>

### Project Structure / Cấu trúc dự án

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

<a id="getting-started"></a>

## Getting Started / Bắt đầu

<a id="prerequisites"></a>

### Prerequisites / Yêu cầu

* [uv](https://docs.astral.sh/uv/) and Python 3.12
* A [Gemini API key](https://aistudio.google.com/apikey) for Flow 2

<a id="installation"></a>

### Installation / Cài đặt

```sh
git clone https://github.com/khgngx/Readifine.git
cd Readifine
uv sync
cp .env.example .env
```

Set your key in `.env` (never in `.env.example`, which is committed). Đặt key trong `.env`, tuyệt đối không đặt trong `.env.example` vì file này được commit:

```env
GEMINI_API_KEY=your-key
```

Optionally download the NLI and NER models ahead of the first run:

```sh
uv run python scripts/download_models.py
```

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="usage"></a>

## Usage / Sử dụng

### Run the app

```sh
uv run streamlit run app.py
```

Paste an article URL or its text, then read the two flows side by side. Dán URL hoặc nội dung bài báo, rồi xem hai luồng phân tích cạnh nhau.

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
| [05 Check fine-tuned models](notebooks/05_check_finetuned_models.ipynb) | Colab-only evaluation of the three fine-tuned models against baselines, with a PASS/FAIL verdict |

Each one opens in Colab, for example [notebook 02](https://colab.research.google.com/github/khgngx/Readifine/blob/main/notebooks/02_finetune_factcheck.ipynb).

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="evaluation"></a>

## Evaluation / Đánh giá

Prepare the datasets, then score any Hugging Face NLI model or Gemini:

```sh
uv run python scripts/prepare_data.py
uv run python scripts/evaluate.py --model <hf_id|gemini> --data data/processed/vifactcheck_test.parquet --out reports/<name>.json
```

Fine-tuned models against their baselines, evaluated on Colab:

| Test set | Model | Accuracy | Macro-F1 |
|---|---|---|---|
| ViFactCheck (1,447) | mDeBERTa-v3 XNLI, zero-shot | 0.774 | 0.776 |
| ViFactCheck (1,447) | mDeBERTa-v3, fine-tuned | 0.880 | **0.881** |
| ReINTEL (429) | majority class | 0.832 | 0.454 |
| ReINTEL (429) | ViSoBERT, fine-tuned | 0.881 | **0.776** |

Gemini comparison on 200 ViFactCheck samples, before fine-tuning:

| Model | Accuracy | Macro-F1 |
|---|---|---|
| `gemini-2.5-flash` | 0.860 | 0.855 |
| mDeBERTa-v3 XNLI, zero-shot | 0.790 | 0.791 |

The fine-tuned model has not been scored on those 200 samples yet, so it is not directly comparable with Gemini. The app still uses the zero-shot model by default; set `NLI_MODEL=khgngx/mdeberta-v3-vi-factcheck` to use the fine-tuned one. See [reports/comparison.md](reports/comparison.md).

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="roadmap"></a>

## Roadmap / Lộ trình

- [x] Two-flow Streamlit app
- [x] Open-source claim verifier and evaluation script
- [x] Data preparation and fine-tuning notebooks
- [x] Zero-shot baselines
- [x] Landing page and scientific workbench UI
- [x] Text Representation lab tied to the NLP syllabus
- [x] Evaluate the fine-tuned fact-checking and ReINTEL models
- [x] Optional ReINTEL signal in Flow 1 (`REINTEL_MODEL`)
- [ ] Score the fine-tuned model on the Gemini comparison subset

See the [roadmap](docs/ROADMAP.md) and the [open issues](https://github.com/khgngx/Readifine/issues).

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="contributing"></a>

## Contributing / Đóng góp

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'feat: add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

Please respect each news site's `robots.txt` and terms of use, and only show short excerpts with a link to the original article. Vui lòng tôn trọng `robots.txt` và điều khoản của các trang báo, chỉ hiển thị trích đoạn ngắn kèm link bài gốc.

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="license"></a>

## License / Giấy phép

No explicit license file is currently included in this repository. Contact the author for usage permissions. Repo chưa có file giấy phép, vui lòng liên hệ tác giả để xin phép sử dụng.

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="contact"></a>

## Contact / Liên hệ

Nguyen Van Khang - [@khgngx](https://github.com/khgngx)

Project Link: [https://github.com/khgngx/Readifine](https://github.com/khgngx/Readifine)

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="collaborators"></a>

## Collaborators / Thành viên

<p>
  <a href="https://github.com/khgngx"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/khgngx-dark.png"><img src=".github/assets/khgngx-light.png" width="140" alt="Khang (@khgngx)"></picture></a>&nbsp;&nbsp;&nbsp;<a href="https://antigravity.google/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/anti-dark.png"><img src=".github/assets/anti-light.png" width="140" alt="Anti (Antigravity)"></picture></a>&nbsp;&nbsp;&nbsp;<a href="https://claude.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/claude-dark.png"><img src=".github/assets/claude-light.png" width="140" alt="Claude (Claude Code)"></picture></a>
</p>

<p align="right"><a href="#readme-top"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/top-dark.svg"><img src=".github/assets/top-light.svg" width="26" height="26" alt="Back to top"></picture></a></p>

<a id="acknowledgments"></a>

## Acknowledgments / Lời cảm ơn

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
