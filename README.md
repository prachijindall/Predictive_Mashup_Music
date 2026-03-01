# 🎧 MUSICON

> *Drop a name. Get a mashup. Simple.*

MUSICON is a web tool built with Python and Flask that takes a singer's name, pulls their top songs off YouTube, slices each track to your chosen length, stitches everything together, and fires the result straight to your inbox — all in one click.

---

## 🚀 What It Does

You provide four inputs — an artist name, number of songs, clip duration, and your email. MUSICON handles the rest:

1. Searches YouTube and downloads audio from the top results using **yt-dlp**
2. Trims every track to your specified duration using **MoviePy**
3. Merges all clips into one continuous MP3
4. Packages it in a ZIP and emails it to you via **Gmail SMTP**

No manual downloading. No editing software. Just a mashup, delivered.

---

## 🛠️ Built With

| Layer | Tools |
|---|---|
| Backend | Python, Flask |
| Audio Processing | MoviePy, yt-dlp |
| Frontend | HTML, CSS |
| Server | Gunicorn |

---

## ⚙️ How to Run Locally

**1. Clone the repo**
```bash
git clone https://github.com/your-username/musicon.git
cd musicon
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Set up environment variables**

Create a `.env` file in the root directory:
```
SENDER_EMAIL=your_email@gmail.com
APP_PASSWORD=your_gmail_app_password
```

> Use a Gmail App Password, not your actual account password. Generate one at myaccount.google.com → Security → App Passwords.

**4. Start the server**
```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

---

## 📋 Input Rules

| Field | Requirement |
|---|---|
| Singer Name | Any artist name |
| Number of Videos | Must be **greater than 10** |
| Duration (seconds) | Must be **greater than 20** |
| Email | Valid email address |

---

## 🔒 Environment Variables

| Variable | Purpose |
|---|---|
| `SENDER_EMAIL` | Gmail address used to send the mashup |
| `APP_PASSWORD` | Gmail App Password for SMTP authentication |

These are never hardcoded — always loaded from `.env`.

---

## 📁 Project Structure

```
musicon/
├── app.py               # Core Flask application
├── 102317155.py         # CLI version of the mashup tool
├── templates/
│   └── index.html       # Frontend form
├── static/
│   └── style.css        # Styling
├── requirements.txt
├── Procfile
└── .env                 # Not committed — local only
```

---

## 💡 Key Concepts Practised

- REST handling with Flask (`GET`/`POST` routes)
- Audio processing and merging via MoviePy
- YouTube audio extraction using yt-dlp
- File I/O, cleanup, and ZIP packaging
- Email delivery via Gmail SMTP over SSL
- Input validation and error handling in Flask

---

## 👤 Author

**Prachi Jindal**  
Roll No. 102317155
