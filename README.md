# 🪔 Prakrit Noun Form Generator

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Last Commit](https://img.shields.io/github/last-commit/svyoma/prakrit-noun-app)
![Repo Size](https://img.shields.io/github/repo-size/svyoma/prakrit-noun-app)
![Issues](https://img.shields.io/github/issues/svyoma/prakrit-noun-app)
![PRs](https://img.shields.io/github/issues-pr/svyoma/prakrit-noun-app)

A simple web application that generates noun forms in Prakrit based on gender and word-ending patterns.

🌐 **Live App**: [prakrit-noun-app.vercel.app](https://prakrit-noun-app.vercel.app/) | Rust Program: [prakrit-noun](https://github.com/svyoma/prakrit-noun)

---

## ✨ Features

- Generates inflected forms by gender and stem ending:
  - **masculine** and **neuter**: **-a**, **-i**, **-u**
  - **feminine**: **-a**, **-ā**, **-i**, **-ī**, **-u**, **-ū**
- Accepts Devanāgarī or Harvard-Kyoto input
- Clean and minimal web interface for quick lookups
- Instant form generation based on input noun
- Shows forms in Devanāgarī and Harvard-Kyoto
- Copy to clipboard and export as CSV
- Validates Prakrit-specific characters and conjuncts
- Responsive design for mobile and desktop

## 📦 Tech Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python (Flask), [Aksharamukha](https://github.com/virtualvinodh/aksharamukha) for transliteration
- **Hosting:** [Vercel](https://vercel.com)

## 🚀 Deploy to Vercel

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/svyoma/prakrit-noun-app)

The project includes `vercel.json` for zero-config deployment. Just connect your GitHub repo to Vercel and it will deploy automatically.

## 🛠️ Local Development

```bash
# Clone the repository
git clone https://github.com/svyoma/prakrit-noun-app.git
cd prakrit-noun-app

# Create a virtual environment and activate it
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Then open `http://localhost:5000` in your browser.

## Usage

The page posts to `POST /generate` with the form fields `word` and `gender` (`masculine`, `feminine` or `neuter`), which you can also call directly:

```bash
curl -s -d word=deva -d gender=masculine http://localhost:5000/generate
```

The reply is a JSON list with one entry per case. The first entry, with the Unicode unescaped:

```json
{"case": "First Case",
 "hk": {"sg": ["devo"], "pl": ["devA"]},
 "devanagari": {"sg": ["देवो"], "pl": ["देवा"]}}
```

Input containing characters or conjuncts that Prakrit does not have returns `{"error": "..."}`.

## 🤝 Contributing

Pull requests are welcome! If you’d like to add support for more noun types or help improve the interface, feel free to fork the repo and submit a PR.

## 📄 License

[MIT](LICENSE). You are free to use, copy and modify this software, including commercially, provided the copyright and licence notice is kept in all copies or substantial portions.

To credit it, keep the `LICENSE` file with the code and, where you describe your project, add:

> Based on Prakrit Noun Form Generator by Vyom A. Shah (https://github.com/svyoma), MIT License.

Transliteration is provided by [Aksharamukha](https://github.com/virtualvinodh/aksharamukha), a separate project under its own licence.

Made with ❤️ for lovers of ancient languages.
