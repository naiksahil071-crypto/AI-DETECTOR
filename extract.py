import os
import cv2
import glob
import shutil

def extract_frames(video_path, output_dir="temp_frames", frame_interval=30, status_element=None):
    """
    Splits video into images with Smart Duration Detection AND Live UI Updates.
    """
    # Clean up previous frames to avoid mixing data
    if os.path.exists(output_dir):
        try:
            shutil.rmtree(output_dir)
        except Exception:
            pass
    os.makedirs(output_dir)

    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"❌ Error opening {video_path}")
        return []

    # --- SMART OPTIMIZATION LOGIC ---
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        
        # Calculate duration in seconds
        if fps > 0:
            duration_sec = total_frames / fps
        else:
            duration_sec = 0 # Fallback if header is broken

        print(f"📏 Video Duration: {duration_sec:.1f} seconds")

        # LOGIC: If video is long (>40s), override the interval
        if duration_sec > 40:
            print("⚡ Long video detected. Switching to 'Speed Mode' (fewer frames)...")
            # Extract roughly 1 frame every 2.5 seconds instead of 1 second
            frame_interval = int(fps * 2.5)
        else:
            # Short video: Stick to high accuracy
            # If frame_interval was passed as 30 (default), try to set it to 1 second exact
            frame_interval = int(fps) if fps > 0 else 30

    except Exception as e:
        print(f"⚠️ Warning: Could not detect duration ({e}). Using default interval.")

    # --- EXTRACTION LOOP ---
    frame_count = 0
    saved = 0
    paths = []

    print(f"🎞️ Processing frames (Interval: every {frame_interval} frames)...")

    while True:
        ret, frame = cap.read()
        if not ret:
            break 

        # Save every Xth frame
        if frame_count % frame_interval == 0:
            name = f"{output_dir}/frame_{saved}.jpg"
            cv2.imwrite(name, frame)
            paths.append(name)
            saved += 1
            
            # --- LIVE UI UPDATE (The New Feature) ---
            if status_element:
                status_element.markdown(f'<div class="frame-log">🎞️ Extracted Frame {saved}...</div>', unsafe_allow_html=True)
        
        frame_count += 1

    cap.release()
    print(f"✅ Done. Extracted {saved} frames.")
    return paths

if __name__ == "__main__":
    # Test run
    videos = glob.glob("temp_videos/*.mp4")
    if videos:
        extract_frames(videos[0])
    else:
        print("No videos found to extract.")