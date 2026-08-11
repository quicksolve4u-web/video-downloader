from flask import Flask, render_template_string, request, send_file
import yt_dlp
import os

app = Flask(__name__)

DOWNLOAD_FOLDER = os.path.join(os.getcwd(), 'downloads')
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Quick Solve - Video & MP3 Downloader</title>
    <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700;900&display=swap" rel="stylesheet">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Tajawal', sans-serif;
        }
        body {
            background-color: #0b0b0b;
            color: #ffffff;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            background-image: radial-gradient(circle at center, #1a1a1a 0%, #0b0b0b 100%);
        }
        .container {
            position: relative;
            width: 100%;
            max-width: 550px;
            background: #121212;
            border: 2px solid #d4af37;
            border-radius: 20px;
            padding: 40px 30px;
            box-shadow: 0 10px 30px rgba(212, 175, 55, 0.25);
            text-align: center;
        }
        .close-btn {
            position: absolute;
            top: 15px;
            right: 20px;
            color: #d4af37;
            font-size: 32px;
            text-decoration: none;
            cursor: pointer;
            line-height: 1;
            transition: color 0.2s ease;
        }
        .close-btn:hover {
            color: #ffffff;
        }
        .logo-title {
            font-size: 38px;
            font-weight: 900;
            background: linear-gradient(135deg, #bf953f, #fc6, #b38728, #fbf5b7, #aa771c);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 5px;
            letter-spacing: 1px;
        }
        .powered-by {
            font-size: 14px;
            color: #ffffff;
            margin-bottom: 25px;
            letter-spacing: 2px;
            text-transform: uppercase;
            font-weight: 400;
        }
        .main-heading {
            font-size: 24px;
            font-weight: 700;
            background: linear-gradient(135deg, #d4af37, #fff2a3, #aa771c);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 20px;
        }
        .tabs {
            display: flex;
            justify-content: center;
            gap: 15px;
            margin-bottom: 20px;
        }
        .tab-btn {
            background: #1e1e1e;
            border: 1px solid #d4af37;
            color: #d4af37;
            padding: 10px 25px;
            border-radius: 30px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 700;
            transition: all 0.3s ease;
        }
        .tab-btn.active, .tab-btn:hover {
            background: linear-gradient(135deg, #bf953f, #aa771c);
            color: #0b0b0b;
            box-shadow: 0 0 15px rgba(212, 175, 55, 0.4);
        }
        .input-group {
            margin-bottom: 15px;
        }
        .url-input {
            width: 100%;
            padding: 14px 20px;
            background: #26201c;
            border: 2px solid #d4af37;
            border-radius: 12px;
            color: #ffffff;
            font-size: 16px;
            outline: none;
            transition: all 0.3s ease;
        }
        .url-input::placeholder {
            color: #a89f91;
        }
        .url-input:focus {
            box-shadow: 0 0 12px rgba(212, 175, 55, 0.6);
            background: #302824;
        }
        select.url-input {
            cursor: pointer;
        }
        select.url-input option {
            background: #121212;
            color: #ffffff;
        }
        .download-btn {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #bf953f, #fc6, #aa771c);
            color: #0b0b0b;
            border: none;
            border-radius: 12px;
            font-size: 18px;
            font-weight: 900;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 5px 15px rgba(212, 175, 55, 0.3);
            margin-top: 5px;
        }
        .download-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(212, 175, 55, 0.5);
        }
        .download-btn.success {
            background: linear-gradient(135deg, #28a745, #218838) !important;
            color: #ffffff !important;
        }
        .download-btn.loading {
            background: #444444 !important;
            color: #aaaaaa !important;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="container">
        <a href="https://Quick-solve-app.web.app" class="close-btn">&times;</a>
        
        <div class="logo-title">Quick Solve</div>
        <div class="powered-by">Powered by Faisal</div>
        
        <div class="main-heading">Video & MP3 Downloader</div>

        <div class="tabs">
            <button type="button" class="tab-btn active" onclick="setMode('video', this)">Video</button>
            <button type="button" class="tab-btn" onclick="setMode('mp3', this)">MP3 Audio</button>
        </div>

        <form id="download-form">
            <input type="hidden" name="mode" id="download-mode" value="video">
            
            <div class="input-group">
                <input type="url" name="url" class="url-input" placeholder="Enter video URL here..." required>
            </div>

            <!-- Quality Selection Dropdown -->
            <div class="input-group" id="quality-group">
                <select name="quality" class="url-input">
                    <option value="best">Best Quality (اعلیٰ ترین معیار)</option>
                    <option value="720">HD - 720p</option>
                    <option value="480">SD - 480p</option>
                    <option value="360">Low - 360p</option>
                </select>
            </div>

            <button type="submit" id="submit-btn" class="download-btn">Start Download</button>
        </form>
    </div>

    <script>
        function setMode(mode, btn) {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById('download-mode').value = mode;
            const input = document.querySelector('.url-input');
            const qualityGroup = document.getElementById('quality-group');

            if(mode === 'mp3') {
                input.placeholder = "Enter audio/song URL here...";
                qualityGroup.style.display = "none"; // Hide quality dropdown for MP3
            } else {
                input.placeholder = "Enter video URL here...";
                qualityGroup.style.display = "block"; // Show quality dropdown for Video
            }
        }

        document.getElementById('download-form').addEventListener('submit', async function(e) {
            e.preventDefault();
            const btn = document.getElementById('submit-btn');
            const formData = new FormData(this);

            btn.className = "download-btn loading";
            btn.innerText = "Downloading... Please wait";
            btn.disabled = true;

            try {
                const response = await fetch('/download', {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    throw new Error('Download failed.');
                }

                const disposition = response.headers.get('Content-Disposition');
                let filename = "downloaded_file";
                if (disposition && disposition.includes('filename=')) {
                    const match = disposition.match(/filename="?([^"]+)"?/);
                    if (match && match[1]) {
                        filename = decodeURIComponent(match[1]);
                    }
                }

                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = filename;
                document.body.appendChild(a);
                a.click();
                a.remove();
                window.URL.revokeObjectURL(url);

                btn.className = "download-btn success";
                btn.innerText = "Download Completed Successfully!";

                setTimeout(() => {
                    btn.className = "download-btn";
                    btn.innerText = "Start Download";
                    btn.disabled = false;
                    document.querySelector('.url-input').value = '';
                }, 4000);

            } catch (error) {
                btn.className = "download-btn";
                btn.style.background = '#dc3545';
                btn.style.color = '#fff';
                btn.innerText = "Download Failed!";
                setTimeout(() => {
                    btn.style.background = '';
                    btn.style.color = '';
                    btn.innerText = "Start Download";
                    btn.disabled = false;
                }, 4000);
            }
        });
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/download', methods=['POST'])
def download():
    url = request.form.get('url')
    mode = request.form.get('mode')
    quality = request.form.get('quality', 'best')
    
    try:
        # کوالٹی کے حساب سے فارمیٹ سیٹ کرنا
        if mode == 'mp3':
            ydl_format = 'bestaudio'
        else:
            if quality == '720':
                ydl_format = 'best[height<=720]'
            elif quality == '480':
                ydl_format = 'best[height<=480]'
            elif quality == '360':
                ydl_format = 'best[height<=360]'
            else:
                ydl_format = 'best'

        ydl_opts = {
            'format': ydl_format,
            'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'cookiefile': 'cookies.txt',
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        return send_file(filename, as_attachment=True)

    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)