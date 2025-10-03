"""
Create a mechanical key icon for the POS system
"""
from PIL import Image, ImageDraw
import os

def create_mechanical_key_icon():
    """Create a mechanical key icon"""
    # Create image with transparent background
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Colors
    key_color = (184, 134, 11)  # Golden color
    shadow_color = (120, 87, 7)  # Darker golden
    
    # Key head (circular part)
    head_center = (size // 4, size // 2)
    head_radius = size // 8
    
    # Draw key head shadow
    draw.ellipse([head_center[0] - head_radius + 2, head_center[1] - head_radius + 2,
                  head_center[0] + head_radius + 2, head_center[1] + head_radius + 2], 
                 fill=shadow_color)
    
    # Draw key head
    draw.ellipse([head_center[0] - head_radius, head_center[1] - head_radius,
                  head_center[0] + head_radius, head_center[1] + head_radius], 
                 fill=key_color, outline=(150, 111, 8), width=3)
    
    # Key hole in head
    hole_radius = head_radius // 3
    draw.ellipse([head_center[0] - hole_radius, head_center[1] - hole_radius,
                  head_center[0] + hole_radius, head_center[1] + hole_radius], 
                 fill=(0, 0, 0, 0))
    
    # Key shaft
    shaft_start = head_center[0] + head_radius
    shaft_end = size - size // 6
    shaft_width = size // 16
    shaft_y = head_center[1]
    
    # Draw shaft shadow
    draw.rectangle([shaft_start + 2, shaft_y - shaft_width//2 + 2,
                    shaft_end + 2, shaft_y + shaft_width//2 + 2], 
                   fill=shadow_color)
    
    # Draw shaft
    draw.rectangle([shaft_start, shaft_y - shaft_width//2,
                    shaft_end, shaft_y + shaft_width//2], 
                   fill=key_color, outline=(150, 111, 8), width=2)
    
    # Key teeth (the cutting part)
    teeth_start = shaft_end - size // 4
    tooth_height = size // 12
    
    # Draw teeth shadow
    for i in range(3):
        tooth_x = teeth_start + i * (size // 20)
        draw.rectangle([tooth_x + 2, shaft_y + shaft_width//2 + 2,
                        tooth_x + size//25 + 2, shaft_y + shaft_width//2 + tooth_height + 2], 
                       fill=shadow_color)
    
    # Draw teeth
    for i in range(3):
        tooth_x = teeth_start + i * (size // 20)
        draw.rectangle([tooth_x, shaft_y + shaft_width//2,
                        tooth_x + size//25, shaft_y + shaft_width//2 + tooth_height], 
                       fill=key_color, outline=(150, 111, 8), width=1)
    
    return img

def main():
    """Create icon files"""
    # Create assets directory if it doesn't exist
    assets_dir = "assets"
    icons_dir = os.path.join(assets_dir, "icons")
    os.makedirs(icons_dir, exist_ok=True)
    
    # Create the icon
    icon = create_mechanical_key_icon()
    
    # Save as ICO file for Windows
    ico_path = os.path.join(icons_dir, "mechanical_key.ico")
    icon.save(ico_path, format='ICO', sizes=[(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)])
    
    # Save as PNG for reference
    png_path = os.path.join(icons_dir, "mechanical_key.png")
    icon.save(png_path, format='PNG')
    
    print(f"✅ Icon created successfully!")
    print(f"📁 ICO file: {ico_path}")
    print(f"📁 PNG file: {png_path}")

if __name__ == "__main__":
    main()
