
class Reservation:
    def __init__(self, name, first_courses, second_courses, completes, color="White", element_size=20, table_id=None, paid=False):  
        self.name = name
        self.first_courses = first_courses
        self.second_courses = second_courses
        self.completes = completes

        self.table_id = table_id
        self.color = color 
        self.element_size = element_size
        self.paid = paid

    def add_to_table(self, table):
        self.table_id = table.id
        table.occupied += self.number_of_people 
    
    def remove_from_table(self, table):
        self.table_id = None
        table.occupied -= self.number_of_people
    
    def draw_on_table(self, canvas, table, chair_number):
        for _ in range(self.number_of_people):
            if table.vertical:
                people_per_row = table.width // self.element_size
                offset_x = (chair_number % people_per_row) * self.element_size 
                offset_y = (self.element_size / 2) + (chair_number // people_per_row) * self.element_size * 2
            
            else:
                people_per_row = table.height // self.element_size
                offset_x = (self.element_size / 2) + (chair_number // people_per_row) * self.element_size * 2
                offset_y = (chair_number % people_per_row) * self.element_size

            canvas.create_rectangle(table.x + offset_x, table.y + offset_y, table.x + offset_x + self.element_size, table.y + offset_y + self.element_size, fill=self.color)
            chair_number += 1  
        
        return chair_number
    
    @property
    def number_of_people(self):
        return self.first_courses + self.second_courses + self.completes