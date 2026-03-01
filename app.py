import os
import zipfile
import smtplib
import re
import time
from email.message import EmailMessage
from flask import Flask, render_template, request
from yt_dlp import YoutubeDL
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import concatenate_audioclips
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# --------------------------------------------------
# Load sender credentials from environment variables
# --------------------------------------------------
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")


# --------------------------------------------------
# Helper Functions
# --------------------------------------------------

def valid_email(email):
    # Basic regex check to verify the email follows a standard format
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)


def clear_folder(folder):
    # Remove all files inside the given folder to free up space
    if os.path.exists(folder):
        for file in os.listdir(folder):
            file_path = os.path.join(folder, file)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except:
                pass


# --------------------------------------------------
# Audio Download Function
# --------------------------------------------------

def download_audios(singer, n):
    # Prepare output directory and wipe any leftover files from previous runs
    os.makedirs("audios", exist_ok=True)
    clear_folder("audios")

    # yt-dlp options: grab best audio quality and convert to 192kbps mp3
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'audios/%(title)s.%(ext)s',
        'noplaylist': True,
        'ignoreerrors': True,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
    }

    with YoutubeDL(ydl_opts) as ydl:
        # Fetch top n YouTube results for the singer's songs
        ydl.download([f"ytsearch{n}:{singer} songs"])


# --------------------------------------------------
# Mashup Creation Function
# --------------------------------------------------

def create_mashup(duration, output):
    clips = []

    for file in os.listdir("audios"):
        if file.endswith(".mp3"):
            path = os.path.join("audios", file)
            audio_clip = AudioFileClip(path)

            # Trim to requested duration without exceeding the file's actual length
            end_time = min(duration, audio_clip.duration)
            clip = audio_clip.subclipped(0, end_time)

            clips.append(clip)

    if not clips:
        raise Exception("No audio files found.")

    # Stitch all trimmed segments together into one continuous track
    final = concatenate_audioclips(clips)
    final.write_audiofile(output)

    # Release resources after writing
    final.close()
    for clip in clips:
        clip.close()

    time.sleep(1)


# --------------------------------------------------
# ZIP Packaging Function
# --------------------------------------------------

def create_zip(mp3_file):
    # Wrap the mp3 in a zip archive for easy email attachment
    zip_name = mp3_file.replace(".mp3", ".zip")

    with zipfile.ZipFile(zip_name, 'w') as zipf:
        zipf.write(mp3_file, arcname=os.path.basename(mp3_file))

    return zip_name


# --------------------------------------------------
# Email Delivery Function
# --------------------------------------------------

def send_email(receiver_email, zip_file):

    if not SENDER_EMAIL or not APP_PASSWORD:
        raise Exception("Email configuration missing.")

    msg = EmailMessage()
    msg['Subject'] = "Your Mashup File 🎧"
    msg['From'] = SENDER_EMAIL
    msg['To'] = receiver_email
    msg.set_content("Hi,\n\nYour mashup is ready and attached below.\n\nHope you enjoy it!\n\n- MUSICON")

    # Attach the zip file as binary data
    with open(zip_file, 'rb') as f:
        msg.add_attachment(
            f.read(),
            maintype='application',
            subtype='zip',
            filename=os.path.basename(zip_file)
        )

    # Establish a secure SSL connection and dispatch the message
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)


# --------------------------------------------------
# Main Flask Route
# --------------------------------------------------

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            singer = request.form['singer']
            n = int(request.form['videos'])
            duration = int(request.form['duration'])
            email = request.form['email']

            # Validate email before proceeding
            if not valid_email(email):
                return "Invalid Email Address"

            # Reject inputs that don't meet minimum requirements
            if n <= 10 or duration <= 20:
                return "Videos must be >10 and Duration >20"

            # Build a safe filename from the singer's name
            safe_name = singer.replace(" ", "_")
            mashup_name = f"{safe_name}_mashup.mp3"

            download_audios(singer, n)
            create_mashup(duration, mashup_name)

            zip_file = create_zip(mashup_name)
            send_email(email, zip_file)

            # Clean up generated files to conserve server storage
            os.remove(mashup_name)
            os.remove(zip_file)
            clear_folder("audios")

            return "Mashup sent to your email successfully!"

        except Exception as e:
            return f"Error: {str(e)}"

    return render_template("index.html")


# --------------------------------------------------
# Application Entry Point
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=False)
