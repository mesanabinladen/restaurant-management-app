class Table:
    def __init__(self, id, room, occupied, chairs, x, y, width, height, element_size=20):
        self.id = id
        self.room = room
        self.occupied = occupied
        self.chairs = chairs
        self.x = x * element_size
        self.y = y *element_size
        self.width = width *element_size
        self.height = height *element_size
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
