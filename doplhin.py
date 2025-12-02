#!/usr/bin/env python3
import json
import os
import requests
from escpos import printer
from flask import Flask, render_template, request, jsonify, session
from flask_session import Session
from PIL import Image, ImageDraw, ImageFont, ImageOps
import pyphen


OLLAMA_IP = "127.0.0.1"
MODEL_NAME = "dolphin-phi:2.7b"

app = Flask(__name__)

def get_lp_devices():
    usb_dir = "/dev/usb"
    if not os.path.exists(usb_dir):
        return []

    return [
        os.path.join(usb_dir, f)
        for f in os.listdir(usb_dir)
        if f.startswith("lp")
    ]


def print_text(text):
    lp_devices = get_lp_devices()
    if not lp_devices:
        print("No /dev/usb/lp* devices found.")
        return False

    dev = lp_devices[0]
    print(f"[Printer] Using printer: {dev}")

    try:
        img_width = 384
        margin = 10
        max_width = img_width - margin * 2

        font_size = 25
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        font = ImageFont.truetype(font_path, font_size)

        hyph = pyphen.Pyphen(lang="en")
        
        def text_width(s):
            bbox = font.getbbox(s)
            return bbox[2] - bbox[0]

        def wrap_text(text):
            wrapped_lines = []

            for paragraph in text.split("\n"):
                words = paragraph.split(" ")
                current = ""

                for word in words:
                    test = (current + " " + word).strip() if current else word

                    if text_width(test) <= max_width:
                        current = test
                    else:
                        # Word is too long → hyphenate
                        if text_width(word) > max_width:
                            pieces = hyph.inserted(word).split("-")
                            for p in pieces:
                                part = p + "-"
                                if current == "":
                                    wrapped_lines.append(part)
                                elif text_width(current + " " + part) <= max_width:
                                    current += " " + part
                                else:
                                    wrapped_lines.append(current)
                                    wrapped_lines.append(part)
                                    current = ""
                        else:
                            wrapped_lines.append(current)
                            current = word

                if current:
                    wrapped_lines.append(current)

            return wrapped_lines

        lines = wrap_text(text)

        ascent, descent = font.getmetrics()
        line_height = ascent + descent + 2

        # 5 cm top margin (approx. 400 px at 8 dots/mm)
        top_margin_px = 400

        img_height = top_margin_px + line_height * len(lines) + margin * 2

        img = Image.new("RGB", (img_width, img_height), "white")
        draw = ImageDraw.Draw(img)

        y = top_margin_px + margin
        for line in lines:
            draw.text((margin, y), line, font=font, fill="black")
            y += line_height
            
        img = img.rotate(180, expand=True)

        p = printer.File(devfile=dev)
        p.image(img)
        p.cut()
        p.close()
        return True

    except Exception as e:
        print("[Printer] Error:", e)
        return False

@app.route("/")
def index():
    return render_template("index.html")  

@app.route("/chat", methods=["POST"])
def ask_ollama():
    url = f"http://{OLLAMA_IP}:11434/api/chat"
    question = request.json.get("message", "")


    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": question}]
    }

    try:
        response = requests.post(url, json=payload, stream=True, timeout=30)
        response.raise_for_status()
    except Exception as e:
        return f"ERROR contacting Ollama: {e}"

    full_text = ""

    for line in response.iter_lines(decode_unicode=True):
        if not line:
            continue
        try:
            obj = json.loads(line)
            if "message" in obj and "content" in obj["message"]:
                full_text += obj["message"]["content"]
        except:
            pass
    
    answer = full_text.strip()
    
    print("\n=== OLLAMA ANSWER ===\n")
    print(answer)
    print("\n======================\n")

    print("[Printer] Printing...")
    ok = print_text(answer)

    if ok:
        print("Printed successfully.")
    else:
        print("Print failed.")

    return jsonify({"reply": ""})
 

def main():
    app.run(debug=True, port=5000,host="0.0.0.0")

if __name__ == "__main__":
    main()

