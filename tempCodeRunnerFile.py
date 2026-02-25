from transformers import CLIPProcessor, CLIPModel # type: ignore
from PIL import Image # pyright: ignore[reportMissingImports]
import glob
import os
import shutil
import torch # pyright: ignore[reportMissingImports]

print("🧠 Loading CLIP Model (The Semantic Brain)...")
# We use the official OpenAI CLIP model. It understands CONCEPTS, not just pixels.
model_id = "openai/clip-vit-base-patch32"
try:
    model = CLIPModel.from_pretrained(model_id)
    processor = CLIPProcessor.from_pretrained(model_id)
except Exception as e:
    print(f"❌ Error loading CLIP: {e}")
    exit()

def analyze_frames(frame_folder="temp_frames"):
    image_files = glob.glob(f"{frame_folder}/*.jpg")
    
    if not image_files:
        print("❌ No frames found to analyze.")
        return 0

    print(f"🔍 Analyzing {len(image_files)} frames using Semantic Logic...")

    # These are the "choices" we give the AI. 
    # It will calculate how much the image matches EACH text.
    possible_classes = [
        "a real photo", 
        "an ai generated image", 
        "midjourney art", 
        "a claymation figure", 
        "a 3d render"
    ]
    
    ai_votes = 0
    total_votes = 0

    for img_path in image_files:
        try:
            image = Image.open(img_path)
            
            # Prepare inputs
            inputs = processor(
                text=possible_classes, 
                images=image, 
                return_tensors="pt", 
                padding=True
            )

            # Run CLIP
            outputs = model(**inputs)
            
            # Calculate probabilities (Softmax)
            probs = outputs.logits_per_image.softmax(dim=1)[0]
            
            # Find the winner
            best_score_index = probs.argmax().item()
            winner_text = possible_classes[best_score_index]
            confidence = probs[best_score_index].item()
            
            # LOGIC: If the winner is NOT "a real photo", count it as AI/Fake
            is_ai = winner_text != "a real photo"
            
            if is_ai:
                ai_votes += 1
                color = "🚨" # Red for AI
            else:
                color = "✅" # Green for Real
                
            total_votes += 1
            
            print(f"   {color} {os.path.basename(img_path)} matches '{winner_text}' ({confidence*100:.1f}%)")

        except Exception as e:
            print(f"   ⚠️ Error: {e}")

    # Final Verdict
    if total_votes > 0:
        ai_percentage = (ai_votes / total_votes) * 100
        print("-" * 30)
        print(f"📊 FINAL CLIP REPORT:")
        print(f"   Frames classified as AI/Art: {ai_percentage:.2f}%")
        
        if ai_percentage > 50:
            print("   🚨 VERDICT: Likely AI-Generated")
        else:
            print("   ✅ VERDICT: Likely Real Footage")
            
        return ai_percentage
    return 0

def cleanup_data():
    """Deletes temporary files."""
    folders = ["temp_videos", "temp_frames"]
    for folder in folders:
        if os.path.exists(folder):
            try:
                shutil.rmtree(folder)
            except Exception:
                pass

if __name__ == "__main__":
    analyze_frames()
    cleanup_data()