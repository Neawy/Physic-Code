# ---- AI ----
import tkinter as tk
import serial
import math
import time

# ---------------- SETTINGS ----------------

PORT = "COM6"
BAUD = 9600

SCAN_SPEED = 0.045
TARGET_LIFETIME = 3.0
DETECTION_INTERVAL = 0.15

# -------------------------------------------

arduino = serial.Serial(PORT, BAUD, timeout=0.01)

root = tk.Tk()
root.title("IR RADAR SYSTEM")
root.geometry("850x650")
root.configure(bg="#07111c")

canvas = tk.Canvas(
    root,
    width=600,
    height=600,
    bg="#07111c",
    highlightthickness=0
)
canvas.pack(side="left", padx=10, pady=10)

panel = tk.Frame(root, bg="#0b1c2b", width=220)
panel.pack(side="right", fill="both", expand=True)

title = tk.Label(
    panel,
    text="RADAR SYSTEM",
    fg="#00ff99",
    bg="#0b1c2b",
    font=("Arial", 17, "bold")
)
title.pack(pady=25)

status = tk.Label(
    panel,
    text="WAITING",
    fg="#ffaa00",
    bg="#0b1c2b",
    font=("Arial", 14, "bold")
)
status.pack(pady=15)

count_label = tk.Label(
    panel,
    text="DETECTIONS: 0",
    fg="white",
    bg="#0b1c2b",
    font=("Arial", 12)
)
count_label.pack(pady=10)

angle_label = tk.Label(
    panel,
    text="ANGLE: 0°",
    fg="#00ccff",
    bg="#0b1c2b",
    font=("Arial", 12)
)
angle_label.pack(pady=10)

info = tk.Label(
    panel,
    text="SIMULATED ANGLE\nNot real object direction",
    fg="#ffbb55",
    bg="#0b1c2b",
    font=("Arial", 10),
    justify="center"
)
info.pack(pady=25)

# Radar configuration
CX = 300
CY = 300
RADIUS = 240

phase = 0
targets = []

detection_count = 0
last_detection_time = 0
detected = False

def draw_radar():
    canvas.delete("all")

    # Radar rings
    for radius in (60, 120, 180, 240):
        canvas.create_oval(
            CX-radius, CY-radius,
            CX+radius, CY+radius,
            outline="#14513f",
            width=1
        )

    # Axes
    canvas.create_line(CX, CY-RADIUS, CX, CY+RADIUS,
                       fill="#14513f")
    canvas.create_line(CX-RADIUS, CY, CX+RADIUS, CY,
                       fill="#14513f")

    # Degree labels
    for angle in range(0, 360, 30):
        rad = math.radians(angle)

        x = CX + (RADIUS + 18) * math.sin(rad)
        y = CY - (RADIUS + 18) * math.cos(rad)

        canvas.create_text(
            x, y,
            text=str(angle),
            fill="#00cc99",
            font=("Arial", 9)
        )

    # Sweep trail
    for i in range(35):
        old_angle = phase - i * 0.035

        x = CX + RADIUS * math.sin(old_angle)
        y = CY - RADIUS * math.cos(old_angle)

        canvas.create_line(
            CX, CY, x, y,
            fill="#103b32",
            width=1
        )

    # Main sweep
    x = CX + RADIUS * math.sin(phase)
    y = CY - RADIUS * math.cos(phase)

    canvas.create_line(
        CX, CY, x, y,
        fill="#00ff99",
        width=2
    )

    # Detection points
    now = time.time()

    for angle, timestamp in targets:
        age = now - timestamp

        if age <= TARGET_LIFETIME:
            rad = math.radians(angle)

            distance = RADIUS * 0.75

            px = CX + distance * math.sin(rad)
            py = CY - distance * math.cos(rad)

            canvas.create_oval(
                px-6, py-6,
                px+6, py+6,
                fill="#ff3333",
                outline="#ff7777"
            )

    # Center
    canvas.create_oval(
        CX-5, CY-5,
        CX+5, CY+5,
        fill="#00ff99",
        outline=""
    )

def read_arduino():
    global detected, detection_count

    while arduino.in_waiting:
        try:
            line = arduino.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            parts = line.split(",")

            if len(parts) == 5 and parts[0] == "IR":
                detected = (parts[2] == "1")
                detection_count = int(parts[3])

                status.config(
                    text="OBJECT DETECTED" if detected else "SCANNING",
                    fg="#ff4444" if detected else "#00ff99"
                )

                count_label.config(
                    text=f"DETECTIONS: {detection_count}"
                )

        except (ValueError, serial.SerialException):
            pass

def update():
    global phase, last_detection_time

    read_arduino()

    # Rotate radar
    phase = (phase + SCAN_SPEED) % (2 * math.pi)

    current_angle = int(math.degrees(phase))

    angle_label.config(text=f"ANGLE: {current_angle}°")

    # Simulated detection at current sweep angle
    now = time.time()

    if detected and now - last_detection_time >= DETECTION_INTERVAL:
        targets.append((current_angle, now))
        last_detection_time = now

    # Remove old points
    targets[:] = [
        target for target in targets
        if now - target[1] <= TARGET_LIFETIME
    ]

    draw_radar()

    root.after(20, update)

def close():
    arduino.close()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", close)

update()
root.mainloop()
