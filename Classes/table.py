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

    @property
    def free_chairs(self):
        return self.chairs - self.occupied