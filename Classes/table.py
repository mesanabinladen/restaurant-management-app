class Table:
    def __init__(self, id, room, occupied, chairs, x, y, width, height):
        self.id = id
        self.room = room
        self.occupied = occupied
        self.chairs = chairs
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.available = True
        self.vertical = self.height > self.width

    def draw(self, canvas):
        x = self.x
        y = self.y
        w = self.width
        h = self.height

        canvas.create_rectangle(x, y, x + w, y + h, fill="brown" if self.available else "gray")
        canvas.create_text(x, y, text=f"Tavolo {self.id}\nLiberi {self.free_chairs}", fill="black", anchor= "sw")
    @property
    def free_chairs(self):
        return self.chairs - self.occupied
