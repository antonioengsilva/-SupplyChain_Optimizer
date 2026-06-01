from PIL import Image, ImageDraw, ImageFont
import os

def process_image():
    try:
        img = Image.open('truck.png')
        w, h = img.size

        draw = ImageDraw.Draw(img)
        
        # As coordenadas da logo (estimadas com base na imagem 2)
        # É no lado esquerdo da carreta.
        box_x1 = int(w * 0.03)
        box_y1 = int(h * 0.35)
        box_x2 = int(w * 0.18)
        box_y2 = int(h * 0.50)

        # Pintar um retângulo escuro por cima da logo "NEON FREIGHT"
        draw.rectangle([box_x1, box_y1, box_x2, box_y2], fill=(25, 30, 40))

        # Escrever "AS Logistica"
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(h * 0.04))
        except:
            font = ImageFont.load_default()

        text1 = "AS"
        text2 = "Logistica"
        
        # Desenhar texto com efeito neon (sombra + cor clara)
        draw.text((box_x1 + int(w*0.02), box_y1 + int(h*0.03)), text1, fill=(0, 255, 255), font=font)
        draw.text((box_x1 + int(w*0.02), box_y1 + int(h*0.08)), text2, fill=(255, 0, 255), font=font)

        # Cortar a imagem para virar um Banner Horizontal (Faixa)
        # Proporção tipo 3.5 : 1
        new_h = int(w / 3.5)
        top = int(h / 2) - int(new_h / 2)
        bottom = top + new_h
        
        banner = img.crop((0, top, w, bottom))
        banner.save('truck_banner.png')
        print("Banner gerado com sucesso!")
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    process_image()
