from flask import Flask, jsonify, request
from flask_cors import CORS
from ytmusicapi import YTMusic
import yt_dlp

app = Flask(__name__)
CORS(app)

yt = YTMusic()

@app.route('/')
def home():
    return jsonify({"status": "ready", "message": "Music API"})

@app.route('/search')
def search():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({"error": "Need query", "results": []})
        
        # Search songs
        results = yt.search(query, filter="songs", limit=20)
        
        # Format response
        songs = []
        for r in results:
            songs.append({
                "id": r.get("videoId", ""),
                "title": r.get("title", ""),
                "artist": r.get("artists", [{}])[0].get("name", "") if r.get("artists") else "",
                "duration": r.get("duration", ""),
                "thumbnail": r.get("thumbnails", [{}])[-1].get("url", "") if r.get("thumbnails") else "",
            })
        
        return jsonify({"results": songs})
        
    except Exception as e:
        return jsonify({"error": str(e), "results": []})

@app.route('/stream_url/<video_id>')
def stream_url(video_id):
    try:
        # Get audio stream URL
        ydl_opts = {'format': 'bestaudio', 'quiet': True}
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f'https://youtube.com/watch?v={video_id}', download=False)
            audio_url = info.get('url', '')
            
            if audio_url:
                return jsonify({
                    "success": True,
                    "url": audio_url,
                    "title": info.get('title', ''),
                    "duration": info.get('duration', 0),
                })
            else:
                return jsonify({"success": False, "error": "No URL"})
                
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == '__main__':
    print("🎵 Server running on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)