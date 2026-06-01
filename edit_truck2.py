from PIL import Image, ImageDraw
import os

def process_image():
    try:
        img = Image.open('truck.png')
        w, h = img.size

        draw = ImageDraw.Draw(img)
        
        # Apagar "NEON FREIGHT" (canto esquerdo)
        draw.rectangle([int(w * 0.03), int(h * 0.35), int(w * 0.20), int(h * 0.48)], fill=(25, 30, 40))

        # Apagar "LUMINA TRANSPORT" (meio/baixo)
        draw.rectangle([int(w * 0.41), int(h * 0.48), int(w * 0.64), int(h * 0.54)], fill=(25, 30, 40))

        # Cortar a imagem colada na carreta (removendo céu e chão desnecessários)
        top = int(h * 0.15)
        bottom = int(h * 0.82)
        
        cropped = img.crop((0, top, w, bottom))
        cropped.save('truck_cropped.png')
        print("Imagem limpa e cortada com sucesso!")
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    process_image()
