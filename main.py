import flet as ft
import easyocr
import cv2
import base64
import numpy as np
import asyncio
from PIL import Image
import tkinter as tk
from tkinter import filedialog

from services.braille_service import text_to_braille
from services.ble_protocol import braille_to_18pin_packets


ocr_reader = easyocr.Reader(["ko", "en"])

EMPTY_IMG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIW2P4//8/AwAI/AL+NCYmAAAAAElFTkSuQmCC"
)


def main(page: ft.Page):
    page.title = "이미지 + 카메라 OCR 점자 앱"
    page.window_width = 420
    page.window_height = 820
    page.scroll = ft.ScrollMode.AUTO

    braille_bits = []
    packets = []

    cap = None
    camera_on = False

    title = ft.Text("📷 이미지 + 카메라 OCR 점자 앱", size=22, weight="bold")

    camera_view = ft.Image(
        src=EMPTY_IMG,
        width=360,
        height=270,
    )

    camera_container = ft.Container(
        content=camera_view,
        width=360,
        height=270,
    )

    input_text = ft.TextField(
        label="OCR 결과 (수정 가능)",
        multiline=True,
        min_lines=3,
        width=360,
    )

    braille_view = ft.Text(size=12)
    packet_view = ft.Text(size=12)
    status_text = ft.Text("대기 중", color="blue")

    # ---------------- 이미지 OCR ----------------
    def open_image_file():
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(
            title="이미지 선택",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg")],
        )
        root.destroy()
        return path

    def ocr_from_file(e):
        path = open_image_file()
        if not path:
            return

        status_text.value = "🔍 이미지 OCR 중..."
        page.update()

        img = Image.open(path)
        img_np = np.array(img)
        result = ocr_reader.readtext(img_np)
        input_text.value = "".join(r[1] for r in result)

        status_text.value = "✅ 이미지 OCR 완료"
        page.update()

    # ---------------- 카메라 루프 ----------------
    async def camera_loop():
        nonlocal cap, camera_on
        while camera_on and cap is not None:
            ret, frame = cap.read()
            if not ret:
                await asyncio.sleep(0.05)
                continue

            ok, buf = cv2.imencode(".jpg", frame)
            if ok:
                camera_view.src_base64 = base64.b64encode(buf).decode()
                camera_view.update()

            await asyncio.sleep(0.05)

    def start_camera(e):
        nonlocal cap, camera_on
        if camera_on:
            return

        # ✅ 핵심 수정: DirectShow 강제 사용
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not cap.isOpened():
            status_text.value = "❌ 카메라 열기 실패"
            page.update()
            return

        camera_on = True
        status_text.value = "📷 카메라 실행 중"
        page.update()
        page.run_task(camera_loop)

    def stop_camera(e):
        nonlocal cap, camera_on
        camera_on = False
        if cap:
            cap.release()
            cap = None

        camera_view.src = EMPTY_IMG
        camera_view.update()
        status_text.value = "⏹ 카메라 중지"
        page.update()

    def capture_and_ocr(e):
        if not camera_on or cap is None:
            return

        ret, frame = cap.read()
        if not ret:
            return

        status_text.value = "🔍 카메라 OCR 중..."
        page.update()

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = ocr_reader.readtext(frame_rgb)
        input_text.value = "".join(r[1] for r in result)

        status_text.value = "✅ 카메라 OCR 완료"
        page.update()

    def convert_braille(e):
        nonlocal braille_bits, packets
        braille_bits = text_to_braille(input_text.value)
        packets = braille_to_18pin_packets(braille_bits)

        braille_view.value = "점자 비트:\n" + " | ".join(braille_bits)
        packet_view.value = "18핀 패킷:"
        for i, p in enumerate(packets):
            packet_view.value += f"\n[{i+1}] {p}"
        page.update()

    def send_ble(e):
        print("=== BLE 전송 ===")
        for p in packets:
            print(p)

    page.add(
        title,
        camera_container,

        ft.Row([
            ft.Button("🖼 이미지 OCR", on_click=ocr_from_file),
            ft.Button("📷 카메라 켜기", on_click=start_camera),
            ft.Button("⏹ 끄기", on_click=stop_camera),
        ], alignment="center"),

        ft.Button("📸 촬영 & OCR", on_click=capture_and_ocr),
        input_text,
        ft.Button("🔤 점자로 변환", on_click=convert_braille),
        braille_view,
        packet_view,
        ft.Button("📡 블루투스로 전송", on_click=send_ble),
        status_text,
    )


if __name__ == "__main__":
    ft.run(main)
