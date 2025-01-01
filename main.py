import json
import os
import tkinter as tk
from reservation import Reservation
from table import Table

def chairs_assignement():
    """
     Assign seats to tables based on reservations.
        The function sorts the reservations and tables in descending order
        based on the number of people and the number of chairs respectively.
        It then assigns tables to reservations in order to satisfy
        as many reservations as possible without splitting groups.
        Args:
            tables (list): List of dictionaries, each containing information
                           about a table, including 'id' and 'chairs' (number of chairs).
            reservations (list): List of dictionaries, each containing information
                                 about a reservation, including 'id' and 'number_of_people'.
        Returns:
            list: List of dictionaries, each containing the assignment of a table
                  to a reservation, with 'table' (table id) and 'reservation' (reservation name).
        Prints:
            str: Message indicating if a reservation cannot be satisfied
                 without splitting the group.
    """
    global tables, reservations

    reservations.sort(reverse=True, key=lambda x: x.number_of_people)
    
    # Assign tables to reservations
    # TODO: This function needs to be refactored to handle cases where the second room is closed
    for res in reservations:
        assigned = False
        for table in tables:
            if table['chairs'] - table['occupied'] >= res.number_of_people:
                res.table_id = table['id']
                table['occupied'] += res.number_of_people
                assigned = True
                break
        if not assigned:
            print(f"Non è possibile soddisfare la Reservation {res['nome']} senza spezzare il gruppo. \
                  NB questa funzione è da rivedere. Se si entra qui, bisognerà ricorsivamente riorganizzare i tables")
    
def add_reservation(new_reservation):
    """
    Aggiunge un nuovo gruppo di persone alle reservations esistenti, cercando di trovare un table disponibile
    o il table che richiede il minor numero di spostamenti di sedie.
    Args:
        tables (list): Lista di dizionari che rappresentano i tables disponibili, ciascuno con chiavi 'id' e 'chairs'.
        reservations (list): Lista di dizionari che rappresentano le reservations esistenti, ciascuno con chiavi 'id' e 'numero_persone'.
        nuovo_gruppo (dict): Dizionario che rappresenta il nuovo gruppo da aggiungere, con chiavi 'id' e 'numero_persone'.
    Returns:
        list: La lista aggiornata delle reservations con il nuovo gruppo aggiunto.
    """
    global tables, reservations

    for table in tables:
        if table['chairs'] - table['occupied'] >= new_reservation.number_of_people:
            new_reservation.table_id = table['id']
            table['occupied'] += new_reservation.number_of_people
            
            reservations.append(new_reservation)  
    
    min_movements = float('inf')
    table_selected = None
    
    for table in tables:
        needed_chairs = new_reservation.number_of_people - ( table['chairs'] - table['occupied'] )
        if needed_chairs > 0 and needed_chairs < min_movements:
            min_movements = needed_chairs
            table_selected = table
    
    if table_selected:
        table_selected['occupied'] += new_reservation.number_of_people
        reservations.append(new_reservation)
    
def display_tables():
    """
    Visualizza una mappa dei tables e delle reservations in una finestra Tkinter.

    Args:
        tables (list): Lista di dizionari contenenti le informazioni sui tables.
    """

    global tables, reservations, canvas, colors

    for table in tables:
        x, y, w, h = table['x'], table['y'], table['width'], table['height']
        vertical_table = h > w

        canvas.create_rectangle(x, y, x + w, y + h, fill=colors[-1])
        canvas.create_text(x, y, text=f"Tavolo {table['id']}\nLiberi {table['chairs'] - table['occupied']}", fill="black", anchor= "sw")

        matching_reservations = [res for res in reservations if res.table_id == table['id']]

        chair = 0
        for res in matching_reservations:
            for _ in range(res.number_of_people):
                x, y, w, h = table['x'], table['y'], table['width'], table['height'] 
                
                chair_size = 20 # Dimensione di una sedia visualizzata

                if vertical_table:
                    people_per_row = w // chair_size
                    offset_x = (chair % people_per_row) * chair_size 
                    offset_y = (chair_size / 2) + (chair // people_per_row) * chair_size * 2
                
                else:
                    people_per_row = h // chair_size
                    offset_x = (chair_size / 2) + (chair // people_per_row) * chair_size * 2
                    offset_y = (chair % people_per_row) * chair_size

                canvas.create_rectangle(x + offset_x, y + offset_y, x + offset_x + chair_size, y + offset_y + chair_size, fill=colors[reservations.index(res)])
                chair += 1  

    root.mainloop()

# start program
# Inizializzazione delle variabili
reservations = []
tables = None
colors = [
    "red", "blue", "green", "purple", "orange", "pink", "yellow", "cyan", "magenta", "lime",
    "indigo", "violet", "gold", "silver", "teal", "navy", "coral", "salmon", "khaki", "plum", "brown"
] # l'ultimo è il colore dei tavoli vuoti

root = tk.Tk()
root.title("Mappa dei tavoli e delle prenotazioni")

canvas = tk.Canvas(root, width=1024, height=768)
canvas.pack()

if __name__ == "__main__":

    config_path = os.path.join(os.path.dirname(__file__), 'tables.json')
    with open(config_path) as f:
        tables = json.load(f)
        
        tables.sort(key=lambda x: (x['room'] != 'bar', -x['chairs']))
        
        # Trasforma la lista di dizionari in una lista di oggetti Table
        tables_array = [
            Table(**table_dict) for table_dict in tables
        ]

        reservations.append(Reservation("pippo", 4))  
        reservations.append(Reservation("pluto", 2))
        reservations.append(Reservation("paperino", 6))
        reservations.append(Reservation("banana", 12))
        reservations.append(Reservation("cacca", 15))
        reservations.append(Reservation("topolino", 3))

        chairs_assignement()

        print("Assegnazioni dopo aggiunta nuovo gruppo:", reservations)

        display_tables()
        
        # new_reservation = Reservation('topolino', 10)
        # add_reservation(new_reservation)
        
        # display_tables()
