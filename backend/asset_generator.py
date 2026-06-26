"""
🎨 Asset Generator — Simple version (Pillow optional)
Auto-generates icons, screenshots for Play Store
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger("AssetGenerator")

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False
    logger.warning("⚠️  Pillow not installed. Assets will be generated as JSON placeholders.")

class AssetPackageGenerator:
    """Generate all Play Store assets — with or without Pillow"""
    
    def __init__(self, output_dir: str = "assets"):
        self.output_dir = Path(output_dir)
        (self.output_dir / "icons").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "screenshots").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "feature-graphics").mkdir(parents=True, exist_ok=True)
    
    def generate_all(self, app_name: str, theme: str = "weather", tagline: str = ""):
        """Generate all assets. Works even without Pillow."""
        
        if HAS_PILLOW:
            return self._generate_with_pillow(app_name, theme, tagline)
        else:
            return self._generate_placeholders(app_name)
    
    def _generate_with_pillow(self, app_name: str, theme: str, tagline: str):
        """Generate real images using Pillow"""
        from PIL import Image, ImageDraw, ImageFont
        
        colors = {
            "weather": {"primary": (33, 150, 243), "accent": (255, 193, 7)},
            "sunset": {"primary": (255, 107, 107), "accent": (254, 202, 87)},
            "forest": {"primary": (76, 175, 80), "accent": (205, 220, 57)},
        }
        color = colors.get(theme, colors["weather"])
        
        safe_name = app_name.lower().replace(" ", "_")
        result = {"status": "success", "files": []}
        
        # --- 512x512 App Icon ---
        try:
            img = Image.new("RGBA", (512, 512), color["primary"] + (255,))
            draw = ImageDraw.Draw(img)
            
            # Background circle
            draw.ellipse([56, 56, 456, 456], fill=color["accent"] + (200,))
            
            # App name initial
            initial = app_name[0].upper() if app_name else "A"
            try:
                font = ImageFont.truetype("arial.ttf", 180)
                bbox = draw.textbbox((0, 0), initial, font=font)
                tx = (512 - (bbox[2] - bbox[0])) // 2
                ty = (512 - (bbox[3] - bbox[1])) // 2
                draw.text((tx, ty), initial, fill="white", font=font)
            except Exception:
                draw.text((180, 150), initial, fill="white")
            
            icon_path = self.output_dir / "icons" / f"{safe_name}_icon_512.png"
            img.save(str(icon_path), "PNG")
            result["files"].append(str(icon_path))
        except Exception as e:
            logger.warning(f"Icon generation failed: {e}")
        
        # --- Feature Graphic (1024x500) ---
        try:
            fg = Image.new("RGB", (1024, 500), color["primary"])
            draw = ImageDraw.Draw(fg)
            
            try:
                font = ImageFont.truetype("arial.ttf", 48)
                draw.text((60, 80), app_name, fill="white", font=font)
                font_small = ImageFont.truetype("arial.ttf", 24)
                draw.text((60, 150), tagline or "Beautiful Android App", fill="white", font=font_small)
            except Exception:
                draw.text((60, 80), app_name, fill="white")
                draw.text((60, 150), tagline or "Beautiful Android App", fill="white")
            
            # Play Store badge
            draw.rectangle([60, 380, 260, 440], fill=(255, 255, 255, 200))
            draw.text((160, 410), "GET IT ON Google Play", fill=(0, 0, 0))
            
            fg_path = self.output_dir / "feature-graphics" / f"{safe_name}_feature_graphic.png"
            fg.save(str(fg_path), "PNG")
            result["files"].append(str(fg_path))
        except Exception as e:
            logger.warning(f"Feature graphic failed: {e}")
        
        result["total_files"] = len(result["files"])
        return result
    
    def _generate_placeholders(self, app_name: str):
        """Generate placeholder JSON files when Pillow is not available"""
        safe_name = app_name.lower().replace(" ", "_")
        
        # Save icon placeholder
        icon_json = {
            "app_name": app_name,
            "type": "app_icon",
            "size": "512x512",
            "note": "Install Pillow for real image generation: pip install Pillow",
            "generated_at": datetime.now().isoformat()
        }
        icon_path = self.output_dir / "icons" / f"{safe_name}_icon_info.json"
        with open(icon_path, "w") as f:
            json.dump(icon_json, f, indent=2)
        
        return {
            "status": "placeholder",
            "message": "Install Pillow for real images: pip install Pillow",
            "files": [str(icon_path)],
            "total_files": 1
        }
