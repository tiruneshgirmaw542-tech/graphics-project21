import tkinter as tk
import math
import time
import random

# Enhanced Hotel Management System with village-like animations
# Features animated backgrounds, moving elements, and immersive graphics

WIDTH, HEIGHT = 1024, 720

ROOM_COLORS = {
    "available": "#4CAF50",
    "selected": "#FFEB3B",
    "booked": "#F44336",
    "frame": "#2196F3",
}

FONT_COLOR = "#F0F0F0"
BG_COLOR = "#87CEEB"  # Sky blue background
GROUND_COLOR = "#8B4513"  # Brown ground
UI_PANEL = "#263E4F"

ROOM_COST = 1200  # cost in Birr per night


class Cloud:
    def __init__(self, canvas, x, y, size):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.size = size
        self.speed = random.uniform(0.5, 1.5)
        self.id = None
        self.draw()

    def draw(self):
        if self.id:
            for cid in self.id:
                self.canvas.delete(cid)
        # Draw cloud as multiple overlapping circles
        self.id = []
        for i in range(5):
            cx = self.x + i * self.size * 0.3 + random.randint(-5, 5)
            cy = self.y + random.randint(-5, 5)
            circle_id = self.canvas.create_oval(cx - self.size//2, cy - self.size//3,
                                              cx + self.size//2, cy + self.size//3,
                                              fill="white", outline="white")
            self.id.append(circle_id)

    def update(self):
        self.x += self.speed
        if self.x > WIDTH + 100:
            self.x = -100
            self.y = random.randint(50, 150)
        self.draw()


class Tree:
    def __init__(self, canvas, x, y, height):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.height = height
        self.id = None
        self.draw()

    def draw(self):
        if self.id:
            self.canvas.delete(self.id)
        # Tree trunk
        trunk_height = self.height * 0.3
        self.canvas.create_rectangle(self.x - 5, self.y - trunk_height,
                                   self.x + 5, self.y, fill="#8B4513")
        # Tree foliage (multiple circles)
        foliage_y = self.y - trunk_height
        for i in range(3):
            radius = self.height * 0.15
            offset_x = math.sin(time.time() + self.x) * 2  # Wind effect
            cx = self.x + offset_x
            cy = foliage_y - i * radius * 0.5
            self.canvas.create_oval(cx - radius, cy - radius,
                                  cx + radius, cy + radius,
                                  fill="#228B22", outline="#006400")


class Bird:
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(50, 200)
        self.speed_x = random.uniform(1, 3)
        self.speed_y = random.uniform(-0.5, 0.5)
        self.id = None
        self.draw()

    def draw(self):
        if self.id:
            self.canvas.delete(self.id)
        # Simple bird shape (triangle)
        points = [self.x, self.y, self.x + 15, self.y - 5, self.x + 10, self.y + 5]
        self.id = self.canvas.create_polygon(points, fill="#000000")

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y

        if self.x > WIDTH + 20:
            self.x = -20
            self.y = random.randint(50, 200)
        if self.y < 30 or self.y > 220:
            self.speed_y *= -1

        self.draw()


class Room:
    def __init__(self, canvas, index, rect):
        self.canvas = canvas
        self.index = index
        self.rect = rect
        self.booked = False
        self.selected = False
        self.id = None
        self.frame_id = None
        self.window_id = None
        self.draw()

    def draw(self):
        if self.id:
            self.canvas.delete(self.id)
        if self.frame_id:
            self.canvas.delete(self.frame_id)
        if self.window_id:
            self.canvas.delete(self.window_id)

        x1, y1, x2, y2 = self.rect
        color = ROOM_COLORS["available"]
        if self.booked:
            color = ROOM_COLORS["booked"]
        elif self.selected:
            color = ROOM_COLORS["selected"]

        # Room body
        self.id = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=ROOM_COLORS["frame"], width=2)

        # Window
        window_x1 = x1 + 10
        window_y1 = y1 + 10
        window_x2 = x1 + 50
        window_y2 = y1 + 40
        window_color = "#87CEEB" if not self.booked else "#2F4F4F"
        self.window_id = self.canvas.create_rectangle(window_x1, window_y1, window_x2, window_y2,
                                                   fill=window_color, outline="#FFFFFF", width=1)

        if self.selected and not self.booked:
            pulse = 6 + int(math.sin(time.time() * 6) * 4)
            self.frame_id = self.canvas.create_rectangle(x1-pulse, y1-pulse, x2+pulse, y2+pulse,
                                                       outline=ROOM_COLORS["frame"], width=3)

        # Room label
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2 + 20
        text_color = "#000000" if not self.booked else FONT_COLOR
        self.canvas.create_text(cx, cy, text=f"Room {self.index + 1}", fill=text_color, font=("Arial", 10, "bold"))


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
        self.canvas.create_text(cx, cy, text=self.text, fill=FONT_COLOR, font=("Arial", 12, "bold"))

    def is_hovered(self, pos):
        x1, y1, x2, y2 = self.rect
        return x1 <= pos[0] <= x2 and y1 <= pos[1] <= y2


class HotelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Animated Village Hotel Management System")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR)
        self.canvas.pack()

        self.guest_x = -80
        self.guest_y = HEIGHT * 0.75
        self.guest_speed = 2.2
        self.state = "ENTRY"
        self.selected_room = None
        self.payment_start = None
        self.confirmation_timer = 0
        self.payment_message = ""
        self.booked_rooms = 0

        self.rooms = []
        self.buttons = []
        self.clouds = []
        self.trees = []
        self.birds = []

        self.setup_background()
        self.setup_ui()
        self.animate()

    def setup_background(self):
        # Ground
        self.canvas.create_rectangle(0, HEIGHT*0.7, WIDTH, HEIGHT, fill=GROUND_COLOR, outline=GROUND_COLOR)

        # Hotel building base
        self.canvas.create_rectangle(80, HEIGHT*0.5, 780, HEIGHT*0.7, fill="#D2B48C", outline="#8B4513", width=3)
        self.canvas.create_rectangle(80, HEIGHT*0.45, 780, HEIGHT*0.5, fill="#CD853F", outline="#8B4513", width=2)  # Roof

        # Create clouds
        for i in range(5):
            self.clouds.append(Cloud(self.canvas, random.randint(0, WIDTH), random.randint(50, 150), random.randint(30, 60)))

        # Create trees
        for i in range(8):
            x = random.randint(50, WIDTH-50)
            if not (80 <= x <= 780):  # Don't place trees where hotel is
                self.trees.append(Tree(self.canvas, x, HEIGHT*0.7, random.randint(60, 100)))

        # Create birds
        for i in range(3):
            self.birds.append(Bird(self.canvas))

    def setup_ui(self):
        # Hotel sign
        self.canvas.create_rectangle(300, HEIGHT*0.35, 500, HEIGHT*0.42, fill="#8B4513", outline="#654321", width=2)
        self.canvas.create_text(400, HEIGHT*0.385, text="Silk Palace Hotel", fill="#FFD700", font=("Arial", 20, "bold"))

        # Room floor (upper level)
        self.canvas.create_rectangle(90, HEIGHT*0.45, 770, HEIGHT*0.55, fill="#F5DEB3", outline="#D2B48C", width=2)

        # Create rooms
        for i in range(8):
            x = 120 + (i % 4) * 160
            y = HEIGHT*0.47 + (i // 4) * 80
            self.rooms.append(Room(self.canvas, i, (x, y, x+140, y+60)))

        # Control panel
        self.canvas.create_rectangle(800, 120, 1000, 580, fill=UI_PANEL, outline="#FFFFFF", width=2)
        self.canvas.create_text(810, 135, text="Control Panel", fill=FONT_COLOR, font=("Arial", 24, "bold"), anchor="nw")

        # Buttons
        self.book_button = Button(self.canvas, "Book Room", (810, 180, 950, 220), self.book_room)
        self.pay_button = Button(self.canvas, "Confirm Payment", (810, 280, 950, 320), self.confirm_payment)
        self.reset_button = Button(self.canvas, "Reset Booking", (810, 480, 950, 520), self.reset_booking)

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
        # Update background animations
        for cloud in self.clouds:
            cloud.update()
        for tree in self.trees:
            tree.draw()  # Trees animate with wind
        for bird in self.birds:
            bird.update()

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

        # Draw guest animation
        if hasattr(self, 'guest_id'):
            self.canvas.delete(self.guest_id)
        # Guest body (more detailed)
        self.canvas.create_oval(self.guest_x + 10, self.guest_y - 20, self.guest_x + 50, self.guest_y + 10, fill="#FFD700")  # Body
        self.canvas.create_oval(self.guest_x + 25, self.guest_y - 35, self.guest_x + 35, self.guest_y - 15, fill="#FFDBAC")  # Head
        self.canvas.create_oval(self.guest_x + 28, self.guest_y - 32, self.guest_x + 32, self.guest_y - 28, fill="#000000")  # Eye
        # Arms
        self.canvas.create_line(self.guest_x + 15, self.guest_y - 10, self.guest_x + 5, self.guest_y, width=3, fill="#FFDBAC")
        self.canvas.create_line(self.guest_x + 45, self.guest_y - 10, self.guest_x + 55, self.guest_y, width=3, fill="#FFDBAC")
        # Legs
        self.canvas.create_line(self.guest_x + 20, self.guest_y + 10, self.guest_x + 10, self.guest_y + 30, width=4, fill="#000080")
        self.canvas.create_line(self.guest_x + 40, self.guest_y + 10, self.guest_x + 50, self.guest_y + 30, width=4, fill="#000080")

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

        self.state_text_id = self.canvas.create_text(810, 180, text=f"State: {self.state}", fill=FONT_COLOR, font=("Arial", 20), anchor="nw")
        self.booked_text_id = self.canvas.create_text(810, 215, text=f"Booked: {self.booked_rooms}/8", fill=FONT_COLOR, font=("Arial", 20), anchor="nw")

        if self.selected_room and not self.selected_room.booked:
            self.selected_text_id = self.canvas.create_text(810, 255, text=f"Selected: Room {self.selected_room.index + 1}", fill=FONT_COLOR, font=("Arial", 18), anchor="nw")
            self.cost_text_id = self.canvas.create_text(810, 285, text=f"Cost: {ROOM_COST} Birr", fill=FONT_COLOR, font=("Arial", 18), anchor="nw")

        if self.payment_message:
            self.message_text_id = self.canvas.create_text(150, 650, text=self.payment_message, fill="#000000", font=("Arial", 20), anchor="nw")

        if self.state == "ENTRY":
            instruction = "Guest is arriving at the village hotel..."
        elif self.state == "SELECT":
            instruction = "Click a room to select it, then Book Room."
        elif self.state == "PAYMENT":
            instruction = "Confirm payment to complete the booking."
        elif self.state == "CONFIRM":
            instruction = "Booking confirmed! Guest will exit soon..."
        elif self.state == "EXIT":
            instruction = "Guest is leaving the village. Thank you!"
        else:
            instruction = ""

        self.instruction_text_id = self.canvas.create_text(150, 620, text=instruction, fill="#000000", font=("Arial", 24, "bold"), anchor="nw")

        self.root.after(16, self.animate)  # ~60 FPS


def main():
    root = tk.Tk()
    app = HotelApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()