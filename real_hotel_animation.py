import tkinter as tk
import math
import time
import random
try:
    import pygame
    SOUND_ENABLED = True
except ImportError:
    pygame = None
    SOUND_ENABLED = False
import winsound  # Windows built-in sound library
import threading  # For non-blocking sound playback
import os

# Real Hotel Animation System with Enhanced Sound
# Features: One manager, three waiters, many customers, one hotel building, comprehensive sound effects

WIDTH, HEIGHT = 1200, 800

MENU_ITEMS = [
    ("Steak", 950),
    ("Pasta", 650),
    ("Salad", 380),
    ("Soup", 320),
    ("Pizza", 760),
    ("Fish", 820),
    ("Coffee", 120),
    ("Dessert", 280),
]

CUSTOMER_ID_COUNTER = 1

class Character:
    def __init__(self, canvas, x, y, color, size=20):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.color = color
        self.size = size
        self.dx = random.choice([-1, 1]) * random.uniform(0.5, 1.5)
        self.dy = random.choice([-1, 1]) * random.uniform(0.5, 1.5)
        self.id = None
        self.walk_cycle = 0

    def update(self):
        # Move character
        self.x += self.dx
        self.y += self.dy

        # Bounce off walls
        if self.x <= 0 or self.x >= WIDTH - self.size:
            self.dx *= -1
        if self.y <= HEIGHT * 0.4 or self.y >= HEIGHT - self.size:
            self.dy *= -1

        # Keep within bounds
        self.x = max(0, min(WIDTH - self.size, self.x))
        self.y = max(HEIGHT * 0.4, min(HEIGHT - self.size, self.y))

        self.walk_cycle += 0.2

    def draw(self):
        if self.id:
            self.canvas.delete(self.id)

        # Draw legs (walking animation)
        leg_offset = math.sin(self.walk_cycle) * 3
        # Left leg
        self.canvas.create_line(self.x + self.size*0.3, self.y + self.size,
                              self.x + self.size*0.3 + leg_offset, self.y + self.size + 10,
                              fill="black", width=2)
        # Right leg
        self.canvas.create_line(self.x + self.size*0.7, self.y + self.size,
                              self.x + self.size*0.7 - leg_offset, self.y + self.size + 10,
                              fill="black", width=2)

        # Draw body (rectangle for better shape)
        self.id = self.canvas.create_rectangle(self.x + self.size*0.2, self.y, self.x + self.size*0.8,
                                             self.y + self.size*0.7, fill=self.color, outline="black", width=1)

        # Draw arms
        arm_y = self.y + self.size*0.3
        self.canvas.create_line(self.x + self.size*0.1, arm_y, self.x + self.size*0.2, arm_y + 5,
                              fill="black", width=2)
        self.canvas.create_line(self.x + self.size*0.8, arm_y, self.x + self.size*0.9, arm_y + 5,
                              fill="black", width=2)

        # Draw head
        head_size = self.size * 0.6
        self.canvas.create_oval(self.x + self.size*0.2, self.y - head_size*0.5,
                              self.x + self.size*0.8, self.y + head_size*0.5,
                              fill="#FDBCB4", outline="black", width=1)  # Skin color

        # Draw hair
        hair_color = random.choice(["#000000", "#8B4513", "#FFD700"])
        self.canvas.create_oval(self.x + self.size*0.15, self.y - head_size*0.6,
                              self.x + self.size*0.85, self.y - head_size*0.2,
                              fill=hair_color, outline="black", width=1)

        # Draw simple face
        eye_size = 2
        self.canvas.create_oval(self.x + self.size*0.35, self.y - head_size*0.2,
                              self.x + self.size*0.4, self.y - head_size*0.1, fill="black")
        self.canvas.create_oval(self.x + self.size*0.6, self.y - head_size*0.2,
                              self.x + self.size*0.65, self.y - head_size*0.1, fill="black")

        # Simple mouth
        self.canvas.create_arc(self.x + self.size*0.4, self.y - head_size*0.1,
                             self.x + self.size*0.6, self.y + head_size*0.1,
                             start=0, extent=-180, fill="black")

class Manager(Character):
    def __init__(self, canvas):
        super().__init__(canvas, WIDTH * 0.5, HEIGHT * 0.6, "#8B4513", 25)
        self.dx = 0.8
        self.dy = 0.3
        self.patrol_points = [(WIDTH*0.3, HEIGHT*0.6), (WIDTH*0.7, HEIGHT*0.6)]
        self.target_index = 0
        self.earnings = 0
        self.orders_fulfilled = 0
        self.order_history = []

    def update(self):
        target_x, target_y = self.patrol_points[self.target_index]

        # Move towards target
        if abs(self.x - target_x) < 5:
            self.target_index = (self.target_index + 1) % len(self.patrol_points)
        else:
            self.dx = 0.8 if self.x < target_x else -0.8

        self.x += self.dx
        self.y += self.dy * 0.3  # Slower vertical movement

        # Keep within bounds
        self.x = max(0, min(WIDTH - self.size, self.x))
        self.y = max(HEIGHT * 0.4, min(HEIGHT - self.size, self.y))

        self.walk_cycle += 0.15

    def draw(self):
        super().draw()
        # Draw manager suit (jacket)
        self.canvas.create_rectangle(self.x + self.size*0.2, self.y + self.size*0.1,
                                   self.x + self.size*0.8, self.y + self.size*0.5,
                                   fill="#000080", outline="black", width=1)
        # Draw tie
        self.canvas.create_polygon(self.x + self.size*0.45, self.y + self.size*0.1,
                                 self.x + self.size*0.5, self.y + self.size*0.3,
                                 self.x + self.size*0.55, self.y + self.size*0.1,
                                 fill="#FF0000", outline="black")
        # Draw hat
        self.canvas.create_oval(self.x + self.size*0.15, self.y - self.size*0.7,
                              self.x + self.size*0.85, self.y - self.size*0.5,
                              fill="#000000", outline="black", width=1)
        # Draw manager badge/name tag
        self.canvas.create_text(self.x + self.size/2, self.y - 5,
                              text="Manager", fill="red", font=("Arial", 8, "bold"))

class Waiter(Character):
    def __init__(self, canvas, waiter_id, app=None):
        colors = ["#4169E1", "#32CD32", "#FFD700"]  # Blue, Green, Gold
        start_x = WIDTH * (0.2 + waiter_id * 0.2)
        super().__init__(canvas, start_x, HEIGHT * 0.7, colors[waiter_id], 22)
        self.waiter_id = waiter_id
        self.app = app  # Reference to main app for sound effects
        self.serving_customer = None
        self.tray_items = random.randint(1, 3)
        self.target_x = None
        self.target_y = None

    def update(self, tables=None, customers=None, manager=None):
        if self.serving_customer and self.serving_customer.served:
            self.serving_customer = None
            self.target_x = None
            self.target_y = None

        if self.serving_customer and not self.serving_customer.served:
            target_x = self.serving_customer.x
            target_y = self.serving_customer.y
            dx = target_x - self.x
            dy = target_y - self.y
            dist = math.hypot(dx, dy)
            if dist > 5:
                self.dx = dx / dist * 1.8
                self.dy = dy / dist * 1.8
            else:
                self.serving_customer.served = True
                self.serving_customer.order_requested = False
                self.serving_customer.state = "served"
                self.serving_customer.leave_time = time.time()
                self.serving_customer.invoice_paid = True
                self.serving_customer.satisfaction = min(1.0, self.serving_customer.satisfaction + 0.2)

                # Play serving sound
                if self.app:
                    self.app.play_sound('serving')
                    # Play satisfaction sound if customer is very happy
                    if self.serving_customer.satisfaction > 0.8:
                        self.app.play_sound('satisfaction')

                if self.serving_customer.seat:
                    self.serving_customer.seat["occupied"] = False
                    self.serving_customer.seat["customer"] = None
                if manager and self.serving_customer.order_amount:
                    old_earnings = manager.earnings
                    manager.earnings += self.serving_customer.order_amount
                    manager.orders_fulfilled += 1
                    record = f"C{self.serving_customer.customer_id}: {self.serving_customer.order_description} - {self.serving_customer.order_amount} Br"
                    manager.order_history.insert(0, record)
                    if len(manager.order_history) > 6:
                        manager.order_history.pop()

                    # Celebration sounds for earnings milestones
                    if self.app:
                        if old_earnings < 5000 and manager.earnings >= 5000:
                            self.app.play_sound('satisfaction')  # 5000 Br milestone
                        elif old_earnings < 10000 and manager.earnings >= 10000:
                            self.app.play_sound('alert')  # 10000 Br milestone
                self.serving_customer = None
                self.target_x = None
                self.target_y = None
                self.tray_items = random.randint(1, 3)
        else:
            customer_to_serve = None
            if customers:
                waiting_customers = [c for c in customers if c.state == "seated" and c.order_requested and not c.served]
                if waiting_customers:
                    customer_to_serve = min(waiting_customers, key=lambda c: math.hypot(c.x - self.x, c.y - self.y))
            if customer_to_serve:
                self.serving_customer = customer_to_serve
                self.target_x = customer_to_serve.x
                self.target_y = customer_to_serve.y
            elif random.random() < 0.02:  # Random direction change
                self.dx = random.choice([-1, 1]) * random.uniform(0.8, 1.5)
                self.dy = random.choice([-1, 1]) * random.uniform(0.8, 1.5)

        super().update()

        # Random tray item changes when idle
        if not self.serving_customer and random.random() < 0.05:
            self.tray_items = random.randint(1, 3)

    def draw(self):
        super().draw()

        # Draw waiter apron
        self.canvas.create_rectangle(self.x + self.size*0.15, self.y + self.size*0.2,
                                   self.x + self.size*0.85, self.y + self.size*0.6,
                                   fill="#FFFFFF", outline="black", width=1)
        # Draw bow tie
        self.canvas.create_oval(self.x + self.size*0.45, self.y + self.size*0.05,
                              self.x + self.size*0.55, self.y + self.size*0.15,
                              fill="#000000", outline="black")

        # Draw waiter hat
        self.canvas.create_oval(self.x + self.size*0.2, self.y - self.size*0.65,
                              self.x + self.size*0.8, self.y - self.size*0.45,
                              fill="#FFFFFF", outline="black", width=1)

        # Draw waiter tray
        tray_y = self.y - 8
        self.canvas.create_rectangle(self.x + 5, tray_y, self.x + self.size - 5, tray_y + 4,
                                   fill="#C0C0C0", outline="black")

        # Draw tray items
        for i in range(self.tray_items):
            item_x = self.x + 8 + i * 4
            self.canvas.create_oval(item_x, tray_y - 2, item_x + 3, tray_y + 2,
                                  fill=random.choice(["red", "blue", "green", "yellow"]))

        # Draw waiter number and service label
        self.canvas.create_text(self.x + self.size/2, self.y + self.size + 5,
                              text=f"W{self.waiter_id+1}", fill="white", font=("Arial", 7, "bold"))
        if self.serving_customer:
            self.canvas.create_text(self.x + self.size/2, self.y - 18,
                                  text="Serving", fill="white", font=("Arial", 7, "bold"))

class Customer(Character):
    def __init__(self, canvas, app=None):
        global CUSTOMER_ID_COUNTER
        colors = ["#FF69B4", "#87CEEB", "#DDA0DD", "#F0E68C", "#98FB98", "#FFA07A"]
        start_x = random.choice([0, WIDTH - 20])
        super().__init__(canvas, start_x, HEIGHT * 0.75, random.choice(colors), 18)
        self.customer_id = CUSTOMER_ID_COUNTER
        CUSTOMER_ID_COUNTER += 1
        self.app = app  # Reference to main app for sound effects
        self.arrival_time = time.time()
        self.leaving = False
        self.satisfaction = random.uniform(0.5, 1.0)
        self.state = "entering"
        self.seat = None
        self.order_requested = False
        self.served = False
        self.leave_time = None
        self.order_time = None
        self.order_description = None
        self.order_amount = 0
        self.invoice_paid = False
        self.wait_x = WIDTH * 0.1 if start_x < WIDTH/2 else WIDTH * 0.9
        self.wait_y = HEIGHT * 0.7
        self.seating_sound_played = False  # Track if seating sound has been played

    def assign_order(self):
        if not self.order_description:
            self.order_description, self.order_amount = random.choice(MENU_ITEMS)

    def update(self):
        if self.state == "entering" and self.seat:
            tx, ty = self.seat["x"], self.seat["y"]
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 3:
                self.dx = dx / dist * 1.5
                self.dy = dy / dist * 1.5
                self.x += self.dx
                self.y += self.dy
            else:
                self.state = "seated"
                self.x = tx
                self.y = ty
                self.dx = 0
                self.dy = 0
                self.order_time = time.time()
                # Play seating sound once
                if not self.seating_sound_played and self.app:
                    self.app.play_sound('serving')  # Reusing serving sound for seating
                    self.seating_sound_played = True
        elif self.state == "entering" and not self.seat:
            self.state = "waiting"
            self.dx = 0
            self.dy = 0
            self.x = self.wait_x
            self.y = self.wait_y
        elif self.state == "waiting":
            self.dx = 0
            self.dy = 0
            if self.seat:
                self.state = "entering"
        elif self.state == "seated":
            self.dx = 0
            self.dy = 0
            if not self.order_requested and time.time() - self.order_time > random.uniform(2, 5):
                self.order_requested = True
                self.order_time = time.time()
                self.assign_order()
            if self.order_requested and not self.served and time.time() - self.order_time > random.uniform(10, 15):
                self.satisfaction = max(0.3, self.satisfaction - 0.2)
        elif self.state == "served":
            if not hasattr(self, 'eating_start_time'):
                self.eating_start_time = time.time()
                self.state = "eating"
                # Play eating sound
                if self.app:
                    self.app.play_sound('eating')
        elif self.state == "eating":
            if time.time() - self.eating_start_time > random.uniform(8, 12):  # Eat for 8-12 seconds
                self.state = "washing"
                self.washing_start_time = time.time()
                # Play washing sound
                if self.app:
                    self.app.play_sound('washing')
        elif self.state == "washing":
            if time.time() - self.washing_start_time > random.uniform(3, 5):  # Wash for 3-5 seconds
                self.state = "paying"
                self.paying_start_time = time.time()
                # Play payment sound
                if self.app:
                    self.app.play_sound('payment')
        elif self.state == "paying":
            if time.time() - self.paying_start_time > random.uniform(2, 4):  # Pay for 2-4 seconds
                self.state = "leaving"
                self.leaving = True
                # Play door sound when leaving
                if self.app:
                    self.app.play_sound('door')
                if self.x < WIDTH / 2:
                    self.dx = -1.2
                else:
                    self.dx = 1.2
        elif self.state == "leaving":
            self.x += self.dx
            self.y += self.dy
        else:
            super().update()

        if self.leaving and (self.x < -50 or self.x > WIDTH + 50):
            return False
        return True

    def draw(self):
        super().draw()

        # Draw customer clothes (shirt/dress)
        cloth_colors = ["#FF69B4", "#87CEEB", "#DDA0DD", "#F0E68C", "#98FB98", "#FFA07A"]
        cloth_color = random.choice(cloth_colors)
        self.canvas.create_rectangle(self.x + self.size*0.25, self.y + self.size*0.1,
                                   self.x + self.size*0.75, self.y + self.size*0.5,
                                   fill=cloth_color, outline="black", width=1)

        # Draw ordering gesture if requesting order
        if self.state == "seated" and self.order_requested and not self.served:
            # Raise right arm
            self.canvas.create_line(self.x + self.size*0.8, self.y + self.size*0.3,
                                  self.x + self.size*0.9, self.y + self.size*0.1,
                                  fill="black", width=2)

        # Draw customer hat or accessory randomly
        if random.random() < 0.3:
            self.canvas.create_oval(self.x + self.size*0.2, self.y - self.size*0.7,
                                  self.x + self.size*0.8, self.y - self.size*0.5,
                                  fill="#FFD700", outline="black", width=1)  # Hat

        # Draw customer satisfaction indicator
        if self.satisfaction > 0.8:
            mood = "😊"
        elif self.satisfaction > 0.6:
            mood = "😐"
        else:
            mood = "😞"

        self.canvas.create_text(self.x + self.size/2, self.y - 15,
                              text=mood, font=("Arial", 12))

        if self.state == "seated" and self.order_requested and not self.served:
            label = self.order_description if self.order_description else "Order"
            self.canvas.create_text(self.x + self.size/2, self.y - 35,
                                  text=f"{label} ({self.order_amount} Br)", fill="black", font=("Arial", 10, "bold"))
        elif self.state == "eating":
            self.canvas.create_text(self.x + self.size/2, self.y - 35,
                                  text="🍽️ Eating", fill="orange", font=("Arial", 10, "bold"))
        elif self.state == "washing":
            self.canvas.create_text(self.x + self.size/2, self.y - 35,
                                  text="🚰 Washing Hands", fill="blue", font=("Arial", 10, "bold"))
        elif self.state == "paying":
            self.canvas.create_text(self.x + self.size/2, self.y - 35,
                                  text=f"💰 Paying {self.order_amount} Br", fill="green", font=("Arial", 10, "bold"))
        elif self.state == "served":
            self.canvas.create_text(self.x + self.size/2, self.y - 35,
                                  text=f"Paid {self.order_amount} Br", fill="green", font=("Arial", 10, "bold"))

class Table:
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.width = 220
        self.height = 125
        self.seats = []
        self.create_seats()

    def create_seats(self):
        offsets = [(30, 20), (self.width - 30, 20), (30, self.height - 20), (self.width - 30, self.height - 20)]
        for ox, oy in offsets:
            seat_x = self.x + ox
            seat_y = self.y + oy
            self.seats.append({"x": seat_x, "y": seat_y, "occupied": False, "customer": None})

    def draw(self):
        # Draw table legs
        leg_height = 20
        self.canvas.create_rectangle(self.x + 10, self.y + self.height, self.x + 20, self.y + self.height + leg_height,
                                   fill="#8B4513", outline="#654321", width=2)
        self.canvas.create_rectangle(self.x + self.width - 20, self.y + self.height, self.x + self.width - 10, self.y + self.height + leg_height,
                                   fill="#8B4513", outline="#654321", width=2)
        self.canvas.create_rectangle(self.x + 10, self.y + self.height, self.x + 20, self.y + self.height + leg_height,
                                   fill="#8B4513", outline="#654321", width=2)  # Duplicate, perhaps for four legs
        self.canvas.create_rectangle(self.x + self.width - 20, self.y + self.height, self.x + self.width - 10, self.y + self.height + leg_height,
                                   fill="#8B4513", outline="#654321", width=2)

        # Draw table top
        self.canvas.create_rectangle(self.x, self.y, self.x + self.width, self.y + self.height,
                                   fill="#DEB887", outline="#8B4513", width=4)

        # Draw tablecloth
        cloth_hang = 10
        self.canvas.create_rectangle(self.x - cloth_hang, self.y - 5, self.x + self.width + cloth_hang, self.y + self.height + 5,
                                   fill="#FFFFFF", outline="#F5F5F5", width=1)

        # Draw decorative items on table (plates, flowers)
        center_x = self.x + self.width / 2
        center_y = self.y + self.height / 2
        # Plates
        self.canvas.create_oval(center_x - 20, center_y - 20, center_x + 20, center_y + 20,
                              fill="#FFFFFF", outline="#C0C0C0", width=2)
        self.canvas.create_oval(center_x - 10, center_y - 10, center_x + 10, center_y + 10,
                              fill="#F0F0F0", outline="#C0C0C0")
        # Small flower on table
        self.canvas.create_oval(center_x + 30, center_y - 5, center_x + 40, center_y + 5,
                              fill="#FF69B4", outline="#FF1493")
        for angle in range(0, 360, 60):
            px = center_x + 35 + 5 * math.cos(math.radians(angle))
            py = center_y + 5 * math.sin(math.radians(angle))
            self.canvas.create_oval(px - 2, py - 2, px + 2, py + 2,
                                  fill="#FF69B4", outline="#FF1493")

        current_time = time.time()
        for seat in self.seats:
            color = "#8B0000" if seat["occupied"] else "#A0522D"
            wobble = 0
            if seat["occupied"]:
                wobble = math.sin(current_time * 5) * 2  # Wobble effect
            # Draw chair seat
            self.canvas.create_oval(seat["x"] - 14 + wobble, seat["y"] - 14, seat["x"] + 14 + wobble, seat["y"] + 14,
                                   fill=color, outline="#000000", width=2)
            # Draw chair backrest
            self.canvas.create_rectangle(seat["x"] - 10 + wobble, seat["y"] - 25, seat["x"] + 10 + wobble, seat["y"] - 14,
                                       fill=color, outline="#000000", width=2)
            # Draw chair legs
            leg_length = 10
            self.canvas.create_line(seat["x"] - 12 + wobble, seat["y"] + 14, seat["x"] - 12 + wobble, seat["y"] + 14 + leg_length,
                                  fill="#000000", width=2)
            self.canvas.create_line(seat["x"] + 12 + wobble, seat["y"] + 14, seat["x"] + 12 + wobble, seat["y"] + 14 + leg_length,
                                  fill="#000000", width=2)

        self.canvas.create_text(self.x + self.width/2, self.y + self.height + 18,
                              text="Table", fill="black", font=("Arial", 12, "bold"))

class HotelBuilding:
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = WIDTH * 0.25
        self.y = HEIGHT * 0.2
        self.width = WIDTH * 0.5
        self.height = HEIGHT * 0.4
        self.door_open_phase = 0
        self.clouds = [
            {"x": 100, "y": 80, "size": 70, "speed": 0.3},
            {"x": 520, "y": 55, "size": 90, "speed": 0.2},
            {"x": 900, "y": 100, "size": 80, "speed": 0.25},
        ]
        self.window_rows = 3
        self.window_cols = 5
        self.window_light_states = [[random.choice([True, False]) for _ in range(self.window_cols)]
                                    for _ in range(self.window_rows)]
        self.sign_color_phase = 0

    def update(self):
        self.door_open_phase += 0.05
        self.sign_color_phase += 0.04

        if random.random() < 0.02:
            row = random.randrange(self.window_rows)
            col = random.randrange(self.window_cols)
            self.window_light_states[row][col] = not self.window_light_states[row][col]

        for cloud in self.clouds:
            cloud["x"] += cloud["speed"]
            if cloud["x"] - cloud["size"] > WIDTH:
                cloud["x"] = -cloud["size"]
                cloud["y"] = random.uniform(40, 120)

    def draw_sky(self):
        self.canvas.create_oval(50, 30, 130, 110, fill="#FFD700", outline="#FFA500", width=2)
        for cloud in self.clouds:
            cx = cloud["x"]
            cy = cloud["y"]
            size = cloud["size"]
            self.canvas.create_oval(cx, cy, cx + size, cy + size * 0.6,
                                  fill="#FFFFFF", outline="#E0E0E0")
            self.canvas.create_oval(cx + size * 0.2, cy - 10, cx + size * 0.7, cy + size * 0.5,
                                  fill="#F0F8FF", outline="#E0E0E0")
            self.canvas.create_oval(cx + size * 0.4, cy + 5, cx + size * 0.9, cy + size * 0.55,
                                  fill="#F8F8FF", outline="#E0E0E0")

    def draw(self):
        self.draw_sky()

        # Main building
        self.canvas.create_rectangle(self.x, self.y, self.x + self.width, self.y + self.height,
                                   fill="#8B4513", outline="#654321", width=3)

        # Roof
        roof_points = [self.x - 10, self.y, self.x + self.width/2, self.y - 40,
                      self.x + self.width + 10, self.y]
        self.canvas.create_polygon(roof_points, fill="#8B0000", outline="#654321", width=2)

        # Windows
        window_width = self.width * 0.15
        window_height = self.height * 0.2

        for row in range(self.window_rows):
            for col in range(self.window_cols):
                wx = self.x + 20 + col * (self.width * 0.18)
                wy = self.y + 30 + row * (self.height * 0.25)
                window_light_on = self.window_light_states[row][col]
                window_fill = "#FFFACD" if window_light_on else "#87CEEB"
                self.canvas.create_rectangle(wx, wy, wx + window_width, wy + window_height,
                                           fill=window_fill, outline="#4682B4", width=1)

        # Door animation
        door_x = self.x + self.width/2 - 25
        door_y = self.y + self.height - 60
        door_open = abs(math.sin(self.door_open_phase)) > 0.5
        if door_open:
            self.canvas.create_rectangle(door_x, door_y, door_x + 22, door_y + 60,
                                       fill="#3E2723", outline="#000000", width=2)
            self.canvas.create_rectangle(door_x + 28, door_y, door_x + 50, door_y + 60,
                                       fill="#3E2723", outline="#000000", width=2)
        else:
            self.canvas.create_rectangle(door_x, door_y, door_x + 50, door_y + 60,
                                       fill="#654321", outline="#000000", width=2)

        # Sign
        sign_color = "#FFD700" if math.sin(self.sign_color_phase) > 0 else "#FFEC8B"
        self.canvas.create_text(self.x + self.width/2, self.y - 60,
                              text="🏨 GRAND HOTEL 🏨", fill=sign_color,
                              font=("Arial", 24, "bold"))

        # Chimney with smoke
        chimney_x = self.x + self.width - 40
        chimney_y = self.y - 30
        self.canvas.create_rectangle(chimney_x, chimney_y, chimney_x + 15, chimney_y + 25,
                                   fill="#696969", outline="#000000")

        # Animated smoke
        smoke_time = time.time() * 2
        for i in range(3):
            smoke_x = chimney_x + 7 + math.sin(smoke_time + i) * 3
            smoke_y = chimney_y - 10 - i * 15 + math.sin(smoke_time * 1.5 + i) * 2
            smoke_size = 8 - i * 2
            self.canvas.create_oval(smoke_x - smoke_size/2, smoke_y - smoke_size/2,
                                  smoke_x + smoke_size/2, smoke_y + smoke_size/2,
                                  fill="#F5F5F5", outline="#E0E0E0")

        # Decorative flowers around the hotel
        flower_positions = [
            (self.x - 30, self.y + self.height - 20),
            (self.x + self.width + 30, self.y + self.height - 20),
            (self.x + self.width/2 - 50, self.y + self.height + 10),
            (self.x + self.width/2 + 50, self.y + self.height + 10)
        ]
        for fx, fy in flower_positions:
            # Stem
            self.canvas.create_line(fx, fy, fx, fy - 20, fill="#228B22", width=2)
            # Flower petals
            for angle in range(0, 360, 45):
                px = fx + 8 * math.cos(math.radians(angle))
                py = fy - 20 + 8 * math.sin(math.radians(angle))
                self.canvas.create_oval(px - 3, py - 3, px + 3, py + 3,
                                      fill="#FF69B4", outline="#FF1493")

class RealHotelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Real Hotel Animation - Manager, Waiters & Customers")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#87CEEB")  # Sky blue background
        self.canvas.pack()

        # Add control buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=5)

        # Add Customer button
        self.add_customer_btn = tk.Button(button_frame, text="👤 Add Customer",
                                        command=self.manual_add_customer,
                                        font=("Arial", 12, "bold"),
                                        bg="#4CAF50", fg="white",
                                        padx=15, pady=5)
        self.add_customer_btn.pack(side=tk.LEFT, padx=5)

        # View Orders button
        self.view_orders_btn = tk.Button(button_frame, text="📋 View Orders",
                                       command=self.show_order_details,
                                       font=("Arial", 12, "bold"),
                                       bg="#2196F3", fg="white",
                                       padx=15, pady=5)
        self.view_orders_btn.pack(side=tk.LEFT, padx=5)

        # Clear Orders button
        self.clear_orders_btn = tk.Button(button_frame, text="🗑️ Clear Orders",
                                        command=self.clear_all_orders,
                                        font=("Arial", 12, "bold"),
                                        bg="#F44336", fg="white",
                                        padx=15, pady=5)
        self.clear_orders_btn.pack(side=tk.LEFT, padx=5)

        # Initialize sound system
        if SOUND_ENABLED:
            pygame.mixer.init()
        self.sounds = {}
        self.init_sounds()

        self.manager = Manager(self.canvas)
        self.waiters = [Waiter(self.canvas, i, self) for i in range(3)]
        self.customers = []
        self.hotel = HotelBuilding(self.canvas)
        self.tables = [Table(self.canvas, WIDTH * 0.15, HEIGHT * 0.55),
                       Table(self.canvas, WIDTH * 0.45, HEIGHT * 0.55),
                       Table(self.canvas, WIDTH * 0.75, HEIGHT * 0.55)]

        self.stats_text_id = None
        self.add_customer_timer = time.time()

        self.animate()

    def init_sounds(self):
        """Initialize comprehensive sound effects for hotel activities"""
        global SOUND_ENABLED
        self.sounds = {}

        # Define sound effects using Windows system sounds and beeps
        self.sound_effects = {
            'welcome': {'type': 'beep', 'freq': 800, 'duration': 300},  # Welcome bell
            'eating': {'type': 'beep', 'freq': 200, 'duration': 150},   # Soft chewing sound
            'payment': {'type': 'beep', 'freq': 1000, 'duration': 400}, # Cash register
            'washing': {'type': 'beep', 'freq': 300, 'duration': 800},  # Water running
            'alert': {'type': 'system', 'sound': 'SystemAsterisk'},     # Manager alert
            'serving': {'type': 'beep', 'freq': 600, 'duration': 200},  # Waiter serving
            'door': {'type': 'beep', 'freq': 500, 'duration': 250},     # Door opening/closing
            'satisfaction': {'type': 'beep', 'freq': 900, 'duration': 350}, # Happy customer
            'background': {'type': 'sequence', 'notes': [523, 587, 659, 698, 784]} # Restaurant music
        }

        # Try pygame first if available
        if SOUND_ENABLED:
            try:
                pygame.mixer.init()
                pygame.mixer.set_num_channels(16)  # More channels for complex sounds

                # Create enhanced pygame sound effects
                self.create_enhanced_sounds()
            except Exception as e:
                print(f"Pygame sound failed, using Windows sounds: {e}")
                SOUND_ENABLED = False

        # Fallback to Windows sounds if pygame fails
        if not SOUND_ENABLED:
            print("Using Windows system sounds for enhanced audio experience!")

    def create_enhanced_sounds(self):
        """Create enhanced sound effects using pygame"""
        try:
            # Welcome sound - pleasant bell
            self.create_complex_sound('welcome', [
                (800, 0.3, 0.6), (1000, 0.2, 0.4), (1200, 0.1, 0.3)
            ])

            # Eating sound - rhythmic chewing
            self.create_rhythmic_sound('eating', [200, 180, 220, 190], 0.08, 0.3)

            # Payment sound - cash register cha-ching
            self.create_complex_sound('payment', [
                (1000, 0.1, 0.5), (1200, 0.1, 0.5), (1500, 0.2, 0.7)
            ])

            # Washing sound - water running with bubbles
            self.create_water_sound('washing', 300, 0.8, 0.4)

            # Alert sound - urgent notification
            self.create_complex_sound('alert', [
                (1200, 0.1, 0.8), (1000, 0.1, 0.6), (800, 0.1, 0.5)
            ])

            # Serving sound - pleasant service bell
            self.create_complex_sound('serving', [
                (600, 0.15, 0.5), (750, 0.1, 0.4)
            ])

            # Door sound - opening/closing
            self.create_complex_sound('door', [
                (500, 0.2, 0.4), (400, 0.15, 0.3)
            ])

            # Satisfaction sound - happy chime
            self.create_complex_sound('satisfaction', [
                (900, 0.2, 0.6), (1100, 0.15, 0.5), (1300, 0.1, 0.4)
            ])

            # Background music - restaurant ambiance
            self.create_restaurant_music()

        except Exception as e:
            print(f"Enhanced sound creation failed: {e}")

    def create_complex_sound(self, name, tones):
        """Create complex sound from multiple tones"""
        try:
            sample_rate = 44100
            max_duration = max(tone[1] for tone in tones)
            samples = int(sample_rate * max_duration)
            buffer = bytearray()

            for i in range(samples):
                sample_time = i / sample_rate
                mixed_sample = 0

                for freq, duration, volume in tones:
                    if sample_time < duration:
                        # Fade in/out
                        fade = min(sample_time / 0.05, (duration - sample_time) / 0.05, 1.0)
                        mixed_sample += math.sin(2 * math.pi * freq * sample_time) * volume * fade

                # Normalize and convert to byte
                mixed_sample = max(-1, min(1, mixed_sample))
                sample = int(127 + 127 * mixed_sample)
                buffer.append(sample)

            sound = pygame.mixer.Sound(buffer=bytes(buffer))
            self.sounds[name] = sound
        except:
            self.sounds[name] = None

    def create_rhythmic_sound(self, name, frequencies, note_duration, volume):
        """Create rhythmic sound pattern"""
        try:
            sample_rate = 44100
            total_duration = len(frequencies) * note_duration
            samples = int(sample_rate * total_duration)
            buffer = bytearray()

            for i in range(samples):
                sample_time = i / sample_rate
                note_index = int(sample_time / note_duration)
                if note_index < len(frequencies):
                    freq = frequencies[note_index]
                    # Add some variation and fade
                    fade = min(sample_time % note_duration / 0.02,
                             (note_duration - (sample_time % note_duration)) / 0.02, 1.0)
                    sample = int(127 + 127 * math.sin(2 * math.pi * freq * sample_time) * volume * fade)
                else:
                    sample = 127
                buffer.append(sample)

            sound = pygame.mixer.Sound(buffer=bytes(buffer))
            self.sounds[name] = sound
        except:
            self.sounds[name] = None

    def create_water_sound(self, name, base_freq, duration, volume):
        """Create water running sound with bubbles"""
        try:
            sample_rate = 44100
            samples = int(sample_rate * duration)
            buffer = bytearray()

            for i in range(samples):
                t = i / sample_rate
                # Base water sound with some modulation
                water = math.sin(2 * math.pi * base_freq * t) * volume
                # Add bubble effects
                bubble1 = math.sin(2 * math.pi * (base_freq * 1.3) * t) * volume * 0.3
                bubble2 = math.sin(2 * math.pi * (base_freq * 0.7) * t) * volume * 0.2
                # Add some noise for realism
                noise = (random.random() - 0.5) * volume * 0.1

                mixed = water + bubble1 + bubble2 + noise
                mixed = max(-1, min(1, mixed))
                sample = int(127 + 127 * mixed)
                buffer.append(sample)

            sound = pygame.mixer.Sound(buffer=bytes(buffer))
            self.sounds[name] = sound
        except:
            self.sounds[name] = None

    def create_restaurant_music(self):
        """Create soothing restaurant background music"""
        try:
            # Restaurant ambiance - soft jazz-inspired melody
            notes = [
                (523, 1.0), (587, 0.8), (659, 0.6), (698, 0.8),  # C, D, E, F
                (784, 1.0), (880, 0.8), (988, 0.6), (1047, 0.8), # G, A, B, C
                (523, 0.7), (587, 0.6), (659, 0.5)  # Return pattern
            ]

            sample_rate = 44100
            total_duration = sum(note[1] for note in notes)
            samples = int(sample_rate * total_duration)
            buffer = bytearray()
            current_time = 0

            for freq, duration in notes:
                note_samples = int(sample_rate * duration)
                for i in range(note_samples):
                    t = current_time + i / sample_rate
                    # Soft fade in/out for each note
                    fade = min(i / (sample_rate * 0.1),
                             (note_samples - i) / (sample_rate * 0.1), 1.0)
                    # Add some vibrato for musicality
                    vibrato = math.sin(2 * math.pi * 5 * t) * 0.02
                    sample = int(127 + 127 * math.sin(2 * math.pi * freq * (1 + vibrato) * t) * 0.08 * fade)
                    buffer.append(sample)
                current_time += duration

            sound = pygame.mixer.Sound(buffer=bytes(buffer))
            self.sounds['background'] = sound
        except:
            self.sounds['background'] = None

    def create_tone_sound(self, name, frequency, duration, volume=0.5):
        """Create a simple tone sound effect"""
        try:
            sample_rate = 44100
            samples = int(sample_rate * duration)
            buffer = bytearray()

            for i in range(samples):
                # Generate sine wave
                sample = int(127 + 127 * math.sin(2 * math.pi * frequency * i / sample_rate) * volume)
                buffer.append(sample)

            sound = pygame.mixer.Sound(buffer=bytes(buffer))
            self.sounds[name] = sound
        except:
            # Create silent sound if tone generation fails
            self.sounds[name] = None

    def create_background_music(self):
        """Create simple background music"""
        try:
            # Simple melody notes (restaurant ambiance)
            notes = [523, 587, 659, 698, 784, 880]  # C, D, E, F, G, A
            sample_rate = 44100
            duration_per_note = 1.0
            buffer = bytearray()

            for note_freq in notes:
                samples = int(sample_rate * duration_per_note)
                for i in range(samples):
                    # Generate sine wave with fade
                    fade = min(i / (sample_rate * 0.1), (samples - i) / (sample_rate * 0.1), 1.0)
                    sample = int(127 + 127 * math.sin(2 * math.pi * note_freq * i / sample_rate) * 0.1 * fade)
                    buffer.append(sample)

            self.sounds['background'] = pygame.mixer.Sound(buffer=bytes(buffer))
        except:
            self.sounds['background'] = None

    def play_sound(self, sound_name):
        """Play a sound effect with threading for non-blocking playback"""
        if sound_name not in self.sound_effects:
            return

        # Use threading to avoid blocking the animation
        sound_thread = threading.Thread(target=self._play_sound_thread, args=(sound_name,))
        sound_thread.daemon = True
        sound_thread.start()

    def _play_sound_thread(self, sound_name):
        """Internal method to play sound in separate thread"""
        try:
            if SOUND_ENABLED and sound_name in self.sounds and self.sounds[sound_name]:
                # Use pygame sound
                self.sounds[sound_name].play()
            else:
                # Use Windows system sounds
                sound_config = self.sound_effects[sound_name]

                if sound_config['type'] == 'beep':
                    # Simple beep
                    winsound.Beep(sound_config['freq'], sound_config['duration'])
                elif sound_config['type'] == 'system':
                    # System sound
                    winsound.MessageBeep(getattr(winsound, sound_config['sound'], winsound.SND_ALIAS))
                elif sound_config['type'] == 'sequence':
                    # Play sequence of notes
                    for freq in sound_config['notes']:
                        winsound.Beep(freq, 200)
                        time.sleep(0.1)  # Small delay between notes
                else:
                    # Fallback print message
                    print(f"🔊 {sound_name.capitalize()} sound!")

        except Exception as e:
            # Final fallback - just print
            print(f"🔊 {sound_name.capitalize()} sound!")

    def find_free_seat(self):
        for table in self.tables:
            for seat in table.seats:
                if not seat["occupied"]:
                    return seat
        return None

    def add_customer(self):
        if len(self.customers) < 18:  # Max 18 customers
            customer = Customer(self.canvas, self)
            seat = self.find_free_seat()
            if seat:
                seat["occupied"] = True
                seat["customer"] = customer
                customer.seat = seat
            self.customers.append(customer)
            # Play welcome sound for new customer
            self.play_sound('welcome')

    def manual_add_customer(self):
        """Manually add a customer via button click"""
        self.add_customer()

    def show_order_details(self):
        """Show detailed order information in a popup window"""
        order_window = tk.Toplevel(self.root)
        order_window.title("📋 Order Management - Manager View")
        order_window.geometry("600x500")
        order_window.configure(bg="#263E4F")

        # Title
        title_label = tk.Label(order_window, text="🏨 HOTEL ORDER MANAGEMENT",
                             font=("Arial", 16, "bold"), fg="#FFD700", bg="#263E4F")
        title_label.pack(pady=10)

        # Current orders section
        current_frame = tk.Frame(order_window, bg="#263E4F")
        current_frame.pack(pady=5, padx=10, fill=tk.X)

        current_label = tk.Label(current_frame, text="📝 Current Active Orders:",
                               font=("Arial", 12, "bold"), fg="#FFFFFF", bg="#263E4F")
        current_label.pack(anchor=tk.W)

        current_orders = []
        for customer in self.customers:
            if customer.state in ["seated", "served", "eating", "washing", "paying"] and customer.order_requested:
                status = customer.state.capitalize()
                if customer.state == "seated":
                    status = "Waiting for service"
                elif customer.state == "served":
                    status = "Eating soon"
                current_orders.append(f"Customer {customer.customer_id}: {customer.order_description} ({customer.order_amount} Br) - {status}")

        if current_orders:
            for order in current_orders[:8]:  # Show up to 8 orders
                order_label = tk.Label(current_frame, text=f"• {order}",
                                     font=("Arial", 10), fg="#E0E0E0", bg="#263E4F",
                                     wraplength=550, justify=tk.LEFT)
                order_label.pack(anchor=tk.W, padx=10)
        else:
            no_orders_label = tk.Label(current_frame, text="No active orders currently",
                                     font=("Arial", 10), fg="#888888", bg="#263E4F")
            no_orders_label.pack(anchor=tk.W, padx=10)

        # Separator
        separator = tk.Frame(order_window, height=2, bg="#FFFFFF")
        separator.pack(fill=tk.X, padx=10, pady=10)

        # Recent transactions section
        recent_frame = tk.Frame(order_window, bg="#263E4F")
        recent_frame.pack(pady=5, padx=10, fill=tk.X)

        recent_label = tk.Label(recent_frame, text="💰 Recent Transactions:",
                              font=("Arial", 12, "bold"), fg="#FFFFFF", bg="#263E4F")
        recent_label.pack(anchor=tk.W)

        if self.manager.order_history:
            for transaction in self.manager.order_history[-8:]:  # Show last 8 transactions
                trans_label = tk.Label(recent_frame, text=f"✓ {transaction}",
                                     font=("Arial", 10), fg="#90EE90", bg="#263E4F")
                trans_label.pack(anchor=tk.W, padx=10)
        else:
            no_trans_label = tk.Label(recent_frame, text="No transactions yet",
                                    font=("Arial", 10), fg="#888888", bg="#263E4F")
            no_trans_label.pack(anchor=tk.W, padx=10)

        # Statistics section
        stats_frame = tk.Frame(order_window, bg="#263E4F")
        stats_frame.pack(pady=10, padx=10, fill=tk.X)

        stats_label = tk.Label(stats_frame, text="📊 Manager Statistics:",
                             font=("Arial", 12, "bold"), fg="#FFFFFF", bg="#263E4F")
        stats_label.pack(anchor=tk.W)

        active_orders_count = len([c for c in self.customers if c.order_requested and not c.served])
        eating_count = len([c for c in self.customers if c.state == "eating"])
        washing_count = len([c for c in self.customers if c.state == "washing"])
        paying_count = len([c for c in self.customers if c.state == "paying"])

        stats_text = f"""
• Total Earnings: {self.manager.earnings} Birr
• Orders Fulfilled: {self.manager.orders_fulfilled}
• Active Orders: {active_orders_count}
• Currently Eating: {eating_count}
• Washing Hands: {washing_count}
• Paying Bills: {paying_count}
• Total Customers: {len(self.customers)}
        """

        stats_display = tk.Label(stats_frame, text=stats_text.strip(),
                               font=("Arial", 10), fg="#E0E0E0", bg="#263E4F",
                               justify=tk.LEFT)
        stats_display.pack(anchor=tk.W, padx=10)

        # Close button
        close_btn = tk.Button(order_window, text="Close",
                            command=order_window.destroy,
                            font=("Arial", 12, "bold"),
                            bg="#666666", fg="white", padx=20, pady=5)
        close_btn.pack(pady=15)

    def clear_all_orders(self):
        """Clear all order history and reset earnings"""
        self.manager.order_history.clear()
        self.manager.earnings = 0
        self.manager.orders_fulfilled = 0

        # Reset all customers' order states
        for customer in self.customers:
            if customer.state in ["seated", "served", "eating", "washing", "paying"]:
                customer.order_requested = False
                customer.served = False
                customer.invoice_paid = False
                customer.order_description = None
                customer.order_amount = 0

        # Play alert sound
        self.play_sound('alert')

    def draw_amusement_park_background(self):
        # Draw carnival path and park scenery behind the hotel scene
        self.canvas.create_polygon(0, HEIGHT * 0.42,
                                   WIDTH * 0.35, HEIGHT,
                                   WIDTH * 0.65, HEIGHT,
                                   WIDTH, HEIGHT * 0.42,
                                   fill="#F5DEB3", outline="")

        # Draw carnival tent
        tent_x = WIDTH * 0.08
        tent_y = HEIGHT * 0.35
        for i in range(5):
            strip_x = tent_x + i * 48
            self.canvas.create_polygon(strip_x, tent_y + 120,
                                       strip_x + 24, tent_y + 20,
                                       strip_x + 48, tent_y + 120,
                                       fill="#FFD700" if i % 2 == 0 else "#FFFFFF",
                                       outline="#000000")
        self.canvas.create_rectangle(tent_x + 80, tent_y + 120,
                                     tent_x + 160, tent_y + 180,
                                     fill="#FF4500", outline="#000000", width=2)
        self.canvas.create_line(tent_x + 120, tent_y + 120,
                                tent_x + 120, tent_y + 10,
                                fill="#000000", width=4)

        # Draw Ferris wheel
        wheel_cx = WIDTH * 0.85
        wheel_cy = HEIGHT * 0.55
        wheel_r = 90
        self.canvas.create_oval(wheel_cx - wheel_r, wheel_cy - wheel_r,
                               wheel_cx + wheel_r, wheel_cy + wheel_r,
                               outline="#FFFFFF", width=4)
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            x = wheel_cx + math.cos(rad) * wheel_r
            y = wheel_cy + math.sin(rad) * wheel_r
            self.canvas.create_line(wheel_cx, wheel_cy, x, y,
                                    fill="#FFFFFF", width=2)
            self.canvas.create_oval(x - 12, y - 12, x + 12, y + 12,
                                   fill="#FFD700", outline="#FF4500", width=2)
        self.canvas.create_line(wheel_cx, wheel_cy + wheel_r,
                                wheel_cx, wheel_cy + wheel_r + 70,
                                fill="#8B4513", width=6)
        self.canvas.create_line(wheel_cx - 35, wheel_cy + wheel_r + 70,
                                wheel_cx + 35, wheel_cy + wheel_r + 70,
                                fill="#8B4513", width=6)

        # Draw balloons
        balloon_colors = ["#FF0000", "#00CCFF", "#FFDD00", "#66CC66"]
        for i in range(4):
            bx = WIDTH * (0.22 + i * 0.16)
            by = HEIGHT * 0.18 - i * 5
            self.canvas.create_line(bx, by + 20, bx, by + 70,
                                    fill="#555555", width=2)
            self.canvas.create_oval(bx - 14, by - 26, bx + 14, by + 16,
                                   fill=balloon_colors[i % len(balloon_colors)], outline="#000000")

        # Draw park flags
        for i in range(5):
            fx = WIDTH * 0.22 + i * 120
            fy = HEIGHT * 0.32
            self.canvas.create_line(fx, fy, fx, fy - 45, fill="#000000", width=3)
            self.canvas.create_polygon(fx, fy - 45,
                                       fx + 28, fy - 40,
                                       fx, fy - 30,
                                       fill="#FF1493", outline="#000000")

    def animate(self):
        # Start background music if not playing (play occasionally)
        if not SOUND_ENABLED and random.random() < 0.001:  # 0.1% chance per frame
            self.play_sound('background')

        # Manager alerts for high activity
        if len(self.customers) > 15 and random.random() < 0.002:  # Busy restaurant alert
            self.play_sound('alert')

        # Random ambient sounds for atmosphere
        if random.random() < 0.0005:  # Very rare ambient sounds
            ambient_sounds = ['serving', 'door', 'welcome']
            self.play_sound(random.choice(ambient_sounds))

        # Clear canvas
        self.canvas.delete("all")

        # Draw amusement park background
        self.draw_amusement_park_background()

        # Update and draw hotel
        self.hotel.update()
        self.hotel.draw()

        # Draw tables
        for table in self.tables:
            table.draw()

        # Update and draw manager
        self.manager.update()
        self.manager.draw()

        # Update and draw waiters
        for waiter in self.waiters:
            waiter.update(customers=self.customers, manager=self.manager)
            waiter.draw()

        # Assign customers to free seats if available
        for customer in self.customers:
            if customer.state == "entering" and customer.seat is None:
                seat = self.find_free_seat()
                if seat:
                    seat["occupied"] = True
                    seat["customer"] = customer
                    customer.seat = seat

        # Update and draw customers
        self.customers = [customer for customer in self.customers if customer.update()]
        for customer in self.customers:
            customer.draw()

        # Add new customers occasionally
        if time.time() - self.add_customer_timer > random.uniform(2, 4):
            self.add_customer()
            self.add_customer_timer = time.time()

        # Draw stats
        if self.stats_text_id:
            self.canvas.delete(self.stats_text_id)

        stats_text = f"Manager: 1 | Waiters: {len(self.waiters)} | Customers: {len(self.customers)}"
        self.stats_text_id = self.canvas.create_text(10, 10, text=stats_text,
                                                   fill="black", font=("Arial", 16, "bold"), anchor="nw")

        # Manager account panel above the tables
        panel_x1, panel_y1 = WIDTH * 0.08, 80
        panel_x2, panel_y2 = WIDTH * 0.92, 235
        self.canvas.create_rectangle(panel_x1, panel_y1, panel_x2, panel_y2,
                                     fill="#263E4F", outline="#FFFFFF", width=3)
        self.canvas.create_text(panel_x1 + 20, panel_y1 + 20,
                               text="Manager Account", fill="#FFD700",
                               font=("Arial", 22, "bold"), anchor="nw")
        self.canvas.create_text(panel_x1 + 20, panel_y1 + 60,
                               text=f"Earnings: {self.manager.earnings} Br",
                               fill="#FFFFFF", font=("Arial", 16, "bold"), anchor="nw")
        self.canvas.create_text(panel_x1 + 20, panel_y1 + 90,
                               text=f"Orders fulfilled: {self.manager.orders_fulfilled}",
                               fill="#FFFFFF", font=("Arial", 16, "bold"), anchor="nw")
        active_orders = len([c for c in self.customers if c.order_requested and not c.served])
        self.canvas.create_text(panel_x1 + 20, panel_y1 + 120,
                               text=f"Active orders: {active_orders}",
                               fill="#FFFFFF", font=("Arial", 16, "bold"), anchor="nw")
        self.canvas.create_text(panel_x1 + 20, panel_y1 + 150,
                               text="Recent invoices:", fill="#FFFFFF",
                               font=("Arial", 16, "underline"), anchor="nw")
        for i, record in enumerate(self.manager.order_history[:4]):
            self.canvas.create_text(panel_x1 + 20, panel_y1 + 180 + i * 24,
                                   text=record, fill="#E0E0E0", font=("Arial", 14), anchor="nw")

        # Draw title
        self.canvas.create_text(WIDTH/2, 30, text="🏨 HOTEL ANIMATION 🏨",
                              fill="#8B0000", font=("Arial", 28, "bold"), anchor="center")

        self.canvas.create_text(WIDTH/2, 60,
                              text="One Manager • Three Waiters • Many Customers • One Hotel",
                              fill="#2F4F4F", font=("Arial", 14), anchor="center")

        self.root.after(50, self.animate)  # ~20 FPS for smoother animation


def main():
    root = tk.Tk()
    app = RealHotelApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()