import tkinter as tk
import math

window = tk.Tk()
window.title("Pull Chain Lamp 💡")
window.geometry("600x500")
window.resizable(False, False)
window.configure(bg="#141923")

canvas = tk.Canvas(
    window,
    width=600,height=500,
    bg="#151923",
    highlightthickness=0
)
canvas.pack()

is_on = False

def draw_lamp():
    canvas.delete("all")

    # Ceiling
    canvas.create_rectangle(
        0, 0, 600, 35,
        fill="#343B49", outline=""
        )
    # Light glow
    if is_on:
        for i in range(9):
            r = 65 + i * 15
            canvas.create_oval(
                300-r, 180-r,
                300+r, 180+r,
                fill="#292719",
                outline=""
            )
    # Lamp holder
    canvas.create_rectangle(
        270, 35, 330, 65,
        fill="#858585", outline=""
    )

    canvas.create_rectangle(
        260, 60, 340, 78,
        fill="#b0a080", outline="#ded0a0"
    )

    # Bulb
    bulb_color = "#fff4a3" if is_on else "#777777"

    canvas.create_oval(
        260, 75, 340, 175,
        fill=bulb_color,
        outline="#e6d7a0",
        width=3
    )

    canvas.create_rectangle(
        275, 155, 325, 180,
        fill="#aaa28d", outline=""
    )

    # Chain
    chain_length = 105 if not is_on else 125

    canvas.create_line(
        300, 180,
        300, 180 + chain_length,
        fill="#d5b56b",
        width=3,
        tags="chain"
    )

    # Chain link
    for y in range(185, 180 + chain_length, 10):
        canvas.create_oval(
            296, y, 304, y+7,
            outline="#e4c27b",
            width=2,
            tags="chain"
        )

    # Pull handle
    canvas.create_oval(
        290, 180 + chain_length,
        310, 180 + chain_length + 20,
        fill="#d6a64d",
        outline="#ffdc8a",
        width=2,
        tags="chain"
    )

    # Status
    status = "ON ☀️" if is_on else "OFF 🌙"
    color = "#ffe58a" if is_on else "#aaaaaa"

    canvas.create_text(
        300, 410,
        text=status,
        fill=color,
        font=("Arial", 22, "bold")
    )
    canvas.create_text(
        300, 450,
        text="CLICK THE CHAIN TO PULL",
        fill="#9da6b5",
        font=("Arial", 11)
    )

    # Clickable chain
    canvas.tag_bind("chain", "<Button-1>", toggle_lamp)
    canvas.tag_bind("chain", "<Enter>",
                    lambda e: canvas.config(cursor="hand2"))
    canvas.tag_bind("chain", "<Leave>",
                    lambda e: canvas.config(cursor=""))


def toggle_lamp(event=None):
    global is_on
    is_on = not is_on
    draw_lamp()


draw_lamp()

window.mainloop()


    