from flask import Flask, render_template, request, send_file
import yt_dlp
import os
from moviepy.editor import VideoFileClip

app = Flask(__name__)

# ভিডিও সেভ করার ফোল্ডার
UPLOAD_FOLDER = 'downloads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/create_shorts', methods=['POST'])
def create_shorts():
    video_url = request.form.get('url')
    
    # ১. ইউটিউব থেকে ভিডিও ডাউনলোড করা
    ydl_opts = {
        'format': 'best',
        'outtmpl': f'{UPLOAD_FOLDER}/input_video.mp4',
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])

    # ২. AI এর বদলে আমরা এখন ভিডিওর মাঝখান থেকে ১ মিনিটের একটা ক্লিপ কাটবো
    # প্রফেশনাল মেথড: (১০ সেকেন্ড থেকে ৭০ সেকেন্ড পর্যন্ত কাটা)
    input_path = os.path.join(UPLOAD_FOLDER, 'input_video.mp4')
    output_path = os.path.join(UPLOAD_FOLDER, 'final_short.mp4')
    
    with VideoFileClip(input_path) as video:
        # ১০ সেকেন্ড থেকে ১ মিনিট পর্যন্ত ক্লিপ তৈরি
        short_clip = video.subclip(10, 70) 
        # ভিডিও ভার্টিক্যাল (৯:১৬) করার প্রফেশনাল কমান্ড
        final_video = short_clip.resize(height=1920).crop(x_center=video.w/2, width=1080)
        final_video.write_videofile(output_path, codec="libx264")

    return send_file(output_path, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
