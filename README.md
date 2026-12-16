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

- Generates inflected forms for **masculine**, **feminine**, **neuter** nouns ending in:
  - **-a**
  - **-ā**
  - **-i**
  - **-ī**
  - **-u**
  - **ū**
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

## 🤝 Contributing

Pull requests are welcome! If you’d like to add support for more noun types or help improve the interface, feel free to fork the repo and submit a PR.

## 📄 License

This project is open source and available under the MIT License.

Made with ❤️ for lovers of ancient languages.
