import tkinter as tk
import math
import time
import threading

# Hotel Management System with animated room booking and payment simulation.
# Uses tkinter (built-in) instead of pygame for better compatibility.

WIDTH, HEIGHT = 1024, 720

ROOM_COLORS = {
    "available": "#4CAF50",
    "selected": "#FFEB3B",
    "booked": "#F44336",
    "frame": "#2196F3",
}

FONT_COLOR = "#F0F0F0"
BG_COLOR = "#182C3F"
UI_PANEL = "#263E4F"

ROOM_COST = 1200  # cost in Birr per night


class Room:
    def __init__(self, canvas, index, rect):
        self.canvas = canvas
        self.index = index
        self.rect = rect
        self.booked = False
        self.selected = False
        self.id = None
        self.frame_id = None
        self.draw()

    def draw(self):
        color = ROOM_COLORS["available"]
        if self.booked:
            color = ROOM_COLORS["booked"]
        elif self.selected:
            color = ROOM_COLORS["selected"]

        if self.id:
            self.canvas.delete(self.id)
        if self.frame_id:
            self.canvas.delete(self.frame_id)

        x1, y1, x2, y2 = self.rect
        self.id = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=ROOM_COLORS["frame"], width=2)

        if self.selected and not self.booked:
            pulse = 6 + int(math.sin(time.time() * 6) * 4)
            self.frame_id = self.canvas.create_rectangle(x1-pulse, y1-pulse, x2+pulse, y2+pulse,
                                                       outline=ROOM_COLORS["frame"], width=3)

        # Room label
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        text_color = "#000000" if not self.booked else FONT_COLOR
        self.canvas.create_text(cx, cy, text=f"Room {self.index + 1}", fill=text_color, font=("Arial", 12, "bold"))


class Button:
    def __init__(self, canvas, text, rect, command):
        self.canvas = canvas
        self.text = text
        self.rect = rect
        self.command = command
        self.id = None
        self.draw()

    def draw(self, hover=False):
        if self.id:
            self.canvas.delete(self.id)

        x1, y1, x2, y2 = self.rect
        color = "#60A0E0" if hover else "#4090C0"
        self.id = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#FFFFFF", width=2)

        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        self.canvas.create_text(cx, cy, text=self.text, fill=FONT_COLOR, font=("Arial", 14, "bold"))

    def is_hovered(self, pos):
        x1, y1, x2, y2 = self.rect
        return x1 <= pos[0] <= x2 and y1 <= pos[1] <= y2


class HotelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Animated Hotel Management System")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR)
        self.canvas.pack()

        self.guest_x = -80
        self.guest_y = HEIGHT * 0.65
        self.guest_speed = 2.2
        self.state = "ENTRY"
        self.selected_room = None
        self.payment_start = None
        self.confirmation_timer = 0
        self.payment_message = ""
        self.booked_rooms = 0

        self.rooms = []
        self.buttons = []

        self.setup_ui()
        self.animate()

    def setup_ui(self):
        # Hotel background
        self.canvas.create_rectangle(90, 120, 760, 460, fill=UI_PANEL, outline="#FFFFFF", width=4)
        self.canvas.create_text(150, 130, text="Silk Palace Hotel", fill="#FFF199", font=("Arial", 48, "bold"), anchor="nw")
        self.canvas.create_text(150, 180, text="Animated Booking Dashboard", fill="#E0E0E0", font=("Arial", 24), anchor="nw")

        # Create rooms
        for i in range(8):
            x = 150 + (i % 4) * 200
            y = 180 + (i // 4) * 180
            self.rooms.append(Room(self.canvas, i, (x, y, x+160, y+100)))

        # Control panel
        self.canvas.create_rectangle(760, 120, 1000, 580, fill=UI_PANEL, outline="#FFFFFF", width=2)
        self.canvas.create_text(770, 135, text="Control Panel", fill=FONT_COLOR, font=("Arial", 28, "bold"), anchor="nw")

        # Buttons
        self.book_button = Button(self.canvas, "Book Room", (760, 180, 920, 220), self.book_room)
        self.pay_button = Button(self.canvas, "Confirm Payment", (760, 320, 920, 360), self.confirm_payment)
        self.reset_button = Button(self.canvas, "Reset Booking", (760, 520, 920, 560), self.reset_booking)

        self.buttons = [self.book_button, self.pay_button, self.reset_button]

        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_motion)

    def on_click(self, event):
        pos = (event.x, event.y)

        if self.state == "SELECT":
            for room in self.rooms:
                x1, y1, x2, y2 = room.rect
                if x1 <= pos[0] <= x2 and y1 <= pos[1] <= y2 and not room.booked:
                    if self.selected_room:
                        self.selected_room.selected = False
                        self.selected_room.draw()
                    self.selected_room = room
                    room.selected = True
                    room.draw()
                    self.state = "SELECT"
                    break
            if self.selected_room and self.book_button.is_hovered(pos):
                self.state = "PAYMENT"
                self.payment_start = time.time()
                self.payment_message = "Please confirm your payment."
        elif self.state == "PAYMENT":
            if self.pay_button.is_hovered(pos) and self.selected_room and not self.selected_room.booked:
                self.selected_room.booked = True
                self.selected_room.selected = False
                self.selected_room.draw()
                self.booked_rooms += 1
                self.confirmation_timer = time.time()
                self.state = "CONFIRM"
                self.payment_message = f"Room {self.selected_room.index + 1} booked for {ROOM_COST} Birr."
            if self.reset_button.is_hovered(pos):
                self.reset_all()
        elif self.state == "CONFIRM":
            if self.reset_button.is_hovered(pos):
                self.reset_all()

    def on_motion(self, event):
        pos = (event.x, event.y)
        for button in self.buttons:
            hover = button.is_hovered(pos)
            if hasattr(button, '_last_hover') and button._last_hover != hover:
                button.draw(hover)
                button._last_hover = hover
            elif not hasattr(button, '_last_hover'):
                button._last_hover = hover

    def book_room(self):
        if self.selected_room and self.state == "SELECT":
            self.state = "PAYMENT"
            self.payment_start = time.time()
            self.payment_message = "Please confirm your payment."

    def confirm_payment(self):
        if self.selected_room and self.state == "PAYMENT" and not self.selected_room.booked:
            self.selected_room.booked = True
            self.selected_room.selected = False
            self.selected_room.draw()
            self.booked_rooms += 1
            self.confirmation_timer = time.time()
            self.state = "CONFIRM"
            self.payment_message = f"Room {self.selected_room.index + 1} booked for {ROOM_COST} Birr."

    def reset_booking(self):
        self.reset_all()

    def reset_all(self):
        for room in self.rooms:
            room.booked = False
            room.selected = False
            room.draw()
        self.selected_room = None
        self.state = "SELECT"
        self.booked_rooms = 0
        self.payment_message = "All bookings were reset."

    def animate(self):
        # Update guest position
        if self.state == "ENTRY":
            if self.guest_x < WIDTH * 0.35:
                self.guest_x += self.guest_speed
            else:
                self.state = "SELECT"

        if self.state == "PAYMENT" and self.payment_start and (time.time() - self.payment_start) > 12:
            self.payment_message = "Payment timed out. Select the room again."
            self.state = "SELECT"
            if self.selected_room:
                self.selected_room.selected = False
                self.selected_room.draw()
            self.selected_room = None
            self.payment_start = None

        if self.state == "CONFIRM" and (time.time() - self.confirmation_timer) > 4:
            self.state = "EXIT"

        if self.state == "EXIT" and self.guest_x < WIDTH + 80:
            self.guest_x += self.guest_speed * 2
            if self.guest_x > WIDTH + 80:
                self.guest_x = -80
                self.reset_all()
                self.state = "ENTRY"

        # Redraw rooms for animation
        for room in self.rooms:
            if room.selected and not room.booked:
                room.draw()

        # Draw guest
        if hasattr(self, 'guest_id'):
            self.canvas.delete(self.guest_id)
        self.guest_id = self.canvas.create_oval(self.guest_x, self.guest_y, self.guest_x+60, self.guest_y+90, fill="#FFFF00")
        self.canvas.create_oval(self.guest_x+20, self.guest_y+15, self.guest_x+40, self.guest_y+35, fill="#000000")  # head
        self.canvas.create_line(self.guest_x+15, self.guest_y+60, self.guest_x+5, self.guest_y+80, fill="#000000", width=5)  # left leg
        self.canvas.create_line(self.guest_x+45, self.guest_y+60, self.guest_x+55, self.guest_y+80, fill="#000000", width=5)  # right leg

        # Update UI text
        if hasattr(self, 'state_text_id'):
            self.canvas.delete(self.state_text_id)
        if hasattr(self, 'booked_text_id'):
            self.canvas.delete(self.booked_text_id)
        if hasattr(self, 'selected_text_id'):
            self.canvas.delete(self.selected_text_id)
        if hasattr(self, 'cost_text_id'):
            self.canvas.delete(self.cost_text_id)
        if hasattr(self, 'message_text_id'):
            self.canvas.delete(self.message_text_id)
        if hasattr(self, 'instruction_text_id'):
            self.canvas.delete(self.instruction_text_id)

        self.state_text_id = self.canvas.create_text(770, 180, text=f"State: {self.state}", fill=FONT_COLOR, font=("Arial", 24), anchor="nw")
        self.booked_text_id = self.canvas.create_text(770, 215, text=f"Booked Rooms: {self.booked_rooms}", fill=FONT_COLOR, font=("Arial", 24), anchor="nw")

        if self.selected_room and not self.selected_room.booked:
            self.selected_text_id = self.canvas.create_text(770, 255, text=f"Selected: Room {self.selected_room.index + 1}", fill=FONT_COLOR, font=("Arial", 22), anchor="nw")
            self.cost_text_id = self.canvas.create_text(770, 285, text=f"Cost: {ROOM_COST} Birr", fill=FONT_COLOR, font=("Arial", 22), anchor="nw")

        if self.payment_message:
            self.message_text_id = self.canvas.create_text(150, 660, text=self.payment_message, fill="#E0E0E0", font=("Arial", 22), anchor="nw")

        if self.state == "ENTRY":
            instruction = "Guest is arriving for check-in..."
        elif self.state == "SELECT":
            instruction = "Click a room to select it, then Book Room."
        elif self.state == "PAYMENT":
            instruction = "Confirm payment to complete the booking."
        elif self.state == "CONFIRM":
            instruction = "Booking confirmed! Preparing exit animation..."
        elif self.state == "EXIT":
            instruction = "Guest is exiting. Thank you for visiting!"
        else:
            instruction = ""

        self.instruction_text_id = self.canvas.create_text(150, 620, text=instruction, fill=FONT_COLOR, font=("Arial", 28, "bold"), anchor="nw")

        self.root.after(16, self.animate)  # ~60 FPS


def main():
    root = tk.Tk()
    app = HotelApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
