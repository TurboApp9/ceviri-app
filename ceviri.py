import keyboard
import pyperclip
import time
from googletrans import Translator

translator = Translator()

buffer = ""
active = False
history = []
history_index = -1

def translate_text(text):
    try:
        translated = translator.translate(text, src='tr', dest='en')
        return translated.text
    except Exception as e:
        return f"Hata: {str(e)}"

def start_stop():
    global active
    active = not active
    print(f"\nÇeviri {'aktif' if active else 'pasif'} oldu.")

def replace_text(new_text):
    global buffer
    # Metni tamamen sil
    for _ in range(len(buffer) + 20):  # fazladan backspace ile temiz silme
        keyboard.press_and_release('backspace')
        time.sleep(0.01)
    # Yeni metni yapıştır
    pyperclip.copy(new_text)
    time.sleep(0.05)
    keyboard.press_and_release('ctrl+v')
    buffer = new_text

def undo():
    global history_index
    if history_index >= 2:
        history_index -= 2
        text = history[history_index]
        replace_text(text)
        print(f"\nGeri alındı: {text}")
    else:
        print("\nGeri alınacak geçmiş yok.")

def redo():
    global history_index
    if history_index + 2 < len(history):
        history_index += 2
        text = history[history_index]
        replace_text(text)
        print(f"\nİleri alındı: {text}")
    else:
        print("\nİleri alınacak geçmiş yok.")

def on_dot():
    global buffer, history, history_index
    if buffer.strip():
        print(f"\nÇeviriliyor: {buffer}")
        translated = translate_text(buffer)
        if translated.startswith("Hata:"):
            print(translated)
            return
        # Mevcut metni sil, çeviriyi yapıştır
        replace_text(translated)

        # Geçmişe ekle: Türkçe + İngilizce
        history = history[:history_index+1]  # ileri geçmiş varsa kes
        history.append(buffer)               # eski (TR)
        history.append(translated)           # yeni (EN)
        history_index += 2

        print(f"Çeviri yapıldı: {translated}\n")
        buffer = ""

print("Program başladı. F8: Başlat/Durdur | F9: Geri Al | F10: İleri Al | ESC: Çıkış")

keyboard.add_hotkey('f8', start_stop)
keyboard.add_hotkey('f9', undo)
keyboard.add_hotkey('f10', redo)

try:
    while True:
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN:
            key = event.name

            if key == 'esc':
                print("\nÇıkış yapılıyor...")
                break

            if not active:
                continue

            if key == 'backspace':
                if buffer:
                    buffer = buffer[:-1]
            elif key == 'space':
                buffer += ' '
            elif key == 'dot' or key == '.':
                on_dot()
            elif len(key) == 1 and key.isprintable():
                buffer += key

except KeyboardInterrupt:
    print("\nProgram kullanıcı tarafından durduruldu.")
