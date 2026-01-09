import os
from flask import Flask, render_template
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
BUCKET = os.getenv("SUPABASE_BUCKET")



@app.route('/')
def home():
    try:
        # Get list of all event folders
        root_files = supabase.storage.from_(BUCKET).list('events')
        event_names = [f['name'] for f in root_files if f['name'] != '.emptyFolderPlaceholder']
        
        valid_events = []
        for name in event_names:
            # Check content for badges
            photos = supabase.storage.from_(BUCKET).list(f"events/{name}/photos")
            videos = supabase.storage.from_(BUCKET).list(f"events/{name}/videos")
            
            has_photos = any(not f['name'].startswith('.') for f in photos)
            has_videos = any(not f['name'].startswith('.') for f in videos)
            
            # Find a preview image for the card
            preview_url = None
            if has_photos:
                # Find the first file that isn't a hidden system file
                first_photo = next((f['name'] for f in photos if not f['name'].startswith('.')), None)
                if first_photo:
                    preview_url = supabase.storage.from_(BUCKET).get_public_url(f"events/{name}/photos/{first_photo}")
            
            if has_photos or has_videos:
                valid_events.append({
                    "name": name,
                    "has_photos": has_photos,
                    "has_videos": has_videos,
                    "preview_url": preview_url # This will be the card background
                })
        
        return render_template('index.html', events=valid_events)
    except Exception as e:
        return f"Error: {e}"

@app.route('/event/<name>')
def event_page(name):
    # Match your path: events/burial/photos
    photo_path = f"events/{name}/photos"
    video_path = f"events/{name}/videos"
    
    # Fetch file lists
    photo_files = supabase.storage.from_(BUCKET).list(photo_path)
    video_files = supabase.storage.from_(BUCKET).list(video_path)
    
    # Generate public URLs
    photos = [supabase.storage.from_(BUCKET).get_public_url(f"{photo_path}/{f['name']}") 
              for f in photo_files if not f['name'].startswith('.')]
    
    videos = [supabase.storage.from_(BUCKET).get_public_url(f"{video_path}/{f['name']}") 
              for f in video_files if not f['name'].startswith('.')]
              
    return render_template('gallery.html', name=name, photos=photos, videos=videos)

if __name__ == '__main__':
    app.run(debug=True)