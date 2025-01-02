class Reservation:
    def __init__(self, name, number_of_people):
        self.name = name
        self.number_of_people = number_of_people
        self.table_id = None  # default init 

    def add_to_table(self, table):
        self.table_id = table.id
        table.occupied += self.number_of_people 