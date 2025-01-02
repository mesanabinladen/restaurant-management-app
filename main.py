import json
import os
import tkinter as tk
from tkinter import simpledialog
from Classes.reservation import Reservation
from Classes.table import Table

def chairs_assignement():
    """
    Assign seats to tables based on reservations.
    The function sorts the reservations in descending order
    based on the number of people. It then assigns tables to
    reservations in order to satisfy as many reservations as
    possible without splitting groups.
    Args:
        None
    Returns:
        None
    Prints:
        str: Message indicating if a reservation cannot be satisfied
             without splitting the group.
    """
    
    reservations.sort(reverse=True, key=lambda x: x.number_of_people)
    
    # Assign tables to reservations
    # TODO: This function needs to be refactored to handle cases where the second room is closed or some table is unavailable
    for res in reservations:
        assigned = False
        for table in tables:
            if table.free_chairs >= res.number_of_people:
                res.table_id = table.id
                table.occupied += res.number_of_people
                assigned = True
                break
        if not assigned:
            print(f"Non è possibile soddisfare la prenotazione {res['nome']} senza spezzare il gruppo. \
                  NB questa funzione è da rivedere. Se si entra qui, bisognerà ricorsivamente riorganizzare i tables")
    
def add_reservation(new_reservation):
    """
    Adds a new group of people to the existing reservations, trying to find an available table
    or the table that requires the least number of chair movements.
    Args:
        tables (list): List of dictionaries representing the available tables, each with keys 'id' and 'chairs'.
        reservations (list): List of dictionaries representing the existing reservations, each with keys 'id' and 'number_of_people'.
        new_group (dict): Dictionary representing the new group to be added, with keys 'id' and 'number_of_people'.
    Returns:
        list: The updated list of reservations with the new group added.
    """
    seated = False
    for table in tables:
        if table.free_chairs >= new_reservation.number_of_people:
            new_reservation.add_to_table(table)
            seated = True 
            break
    
    if not seated:
        min_movements = float('inf')
        table_selected = None
        
        for table in tables:
            needed_chairs = new_reservation.number_of_people - table.free_chairs
            if needed_chairs > 0 and needed_chairs < min_movements:
                min_movements = needed_chairs
                table_selected = table
        
        if table_selected:
            new_reservation.add_to_table(table_selected)
            seated = True

    if seated:
        reservations.append(new_reservation) 
        draw_tables()
    else:
        print(f"Non è possibile soddisfare la prenotazione {new_reservation.name} senza spezzare il gruppo.")

def draw_tables():
    """
    Displays a map of tables and reservations in a Tkinter window.

    Args:
        tables (list): List of dictionaries containing information about the tables.
    """
    canvas.delete("all")
    update_hmi()

    for table in tables:
        x, y, w, h = table.x, table.y, table.width, table.height
        vertical_table = h > w

        canvas.create_rectangle(x, y, x + w, y + h, fill=colors[-1])
        canvas.create_text(x, y, text=f"Tavolo {table.id}\nLiberi {table.free_chairs}", fill="black", anchor= "sw")
									  
        matching_reservations = [res for res in reservations if res.table_id == table.id]
							
        chair = 0
        for res in matching_reservations:
            for _ in range(res.number_of_people):
                
                if vertical_table:
                    people_per_row = w // element_size
                    offset_x = (chair % people_per_row) * element_size 
                    offset_y = (element_size / 2) + (chair // people_per_row) * element_size * 2
                
                else:
                    people_per_row = h // element_size
                    offset_x = (element_size / 2) + (chair // people_per_row) * element_size * 2
                    offset_y = (chair % people_per_row) * element_size

                canvas.create_rectangle(x + offset_x, y + offset_y, x + offset_x + element_size, y + offset_y + element_size, fill=colors[reservations.index(res)])
                chair += 1  

def remove_reservation_dialog():
    dialog = tk.Toplevel(root)
    dialog.title("Rimuovi Prenotazione")

    tk.Label(dialog, text="Seleziona Prenotazione:").grid(row=0, column=0)

    # Ottieni i nomi delle prenotazioni attuali
    reservation_names = [f"{res.name} - {res.number_of_people}" for res in reservations]
    selected_name = tk.StringVar(dialog)
    selected_name.set(reservation_names[0] if reservation_names else "")

    # Crea il menu a tendina
    name_menu = tk.OptionMenu(dialog, selected_name, *reservation_names)
    name_menu.grid(row=0, column=1)

    def submit():
        name_with_people = selected_name.get()
        if name_with_people:
            name = name_with_people.split(" - ")[0]  # Estrai solo il nome
            global reservations
            reservations = [res for res in reservations if res.name != name]
            draw_tables()
            dialog.destroy()
        else:
            tk.messagebox.showerror("Errore", "Seleziona una prenotazione valida.")

    tk.Button(dialog, text="Rimuovi", command=submit).grid(row=1, column=0, columnspan=2)


def add_reservation_dialog():
    dialog = tk.Toplevel(root)
    dialog.title("Aggiungi Prenotazione")

    tk.Label(dialog, text="Nome:").grid(row=0, column=0)
    name_entry = tk.Entry(dialog)
    name_entry.grid(row=0, column=1)

    tk.Label(dialog, text="Numero di persone:").grid(row=1, column=0)
    people_entry = tk.Entry(dialog)
    people_entry.grid(row=1, column=1)

    def submit():
        name = name_entry.get()
        try:
            number_of_people = int(people_entry.get())
            if name and number_of_people > 0:
                add_reservation(Reservation(name, number_of_people))
                dialog.destroy()


            else:
                tk.messagebox.showerror("Errore", "Inserisci un nome valido e un numero di persone maggiore di 0.")
        except ValueError:
            tk.messagebox.showerror("Errore", "Inserisci un numero valido di persone.")

    tk.Button(dialog, text="Aggiungi", command=submit).grid(row=2, column=0, columnspan=2)
										 
# Funzione per aggiornare lo stato del pulsante di rimozione
def update_hmi():
    if reservations:
        delete_reservation_button.config(state=tk.NORMAL)
    else:
        delete_reservation_button.config(state=tk.DISABLED)

    # Funzione per aggiornare la Listbox delle prenotazioni
    for widget in reservation_frame.winfo_children():
        widget.destroy()
    
    for res in reservations:
        res_frame = tk.Frame(reservation_frame)
        res_frame.pack(fill=tk.X, pady=2)

        res_label = tk.Label(res_frame, text=f"{res.name} - {res.number_of_people}")
        res_label.pack(side=tk.LEFT)

        paid_var = tk.BooleanVar()
        paid_checkbutton = tk.Checkbutton(res_frame, text="Pagato", variable=paid_var)
        paid_checkbutton.pack(side=tk.RIGHT)

def init():
    """
    Initializes the tables and reservations from a JSON file.
    """
    global tables
    
    config_path = os.path.join(os.path.dirname(__file__), 'tables.json')
    with open(config_path) as f:
        tables_dict = json.load(f)
        tables_dict.sort(key=lambda x: (x['room'] != 'bar', -x['chairs']))
        
        # Trasforma la lista di dizionari in una lista di oggetti Table
        tables = [
            Table(**t) for t in tables_dict
        ]

        return True

    return False

# start program
# Inizializzazione delle variabili
reservations = []
tables = None
colors = [
    "red", "blue", "green", "purple", "orange", "pink", "yellow", "cyan", "magenta", "lime",
    "indigo", "violet", "gold", "silver", "teal", "navy", "coral", "salmon", "khaki", "plum", "brown"
] # l'ultimo è il colore dei tavoli vuoti

# Dimensione di una sedia visualizzata. da sostituire con "unità minima del quadrato" e cambiare il json di configurazione
element_size = 20 
vertical_elements = 40
horizontal_elements = 50

# Creazione della finestra Tkinter
root = tk.Tk()
root.title("Santuario di Conche - Mappa dei tavoli e delle prenotazioni")

# Creazione del frame per i pulsanti
button_frame = tk.Frame(root)
button_frame.pack(side=tk.TOP, fill=tk.X)

# Aggiungi il pulsante per aprire la finestra di dialogo
add_reservation_button = tk.Button(button_frame, text="Aggiungi Prenotazione", command=add_reservation_dialog, width=10, height=2, wraplength=70)
add_reservation_button.pack(side=tk.LEFT)

# Aggiungi il pulsante per aprire la finestra di dialogo
delete_reservation_button = tk.Button(button_frame, text="Rimuovi Prenotazione", command=remove_reservation_dialog, width=10, height=2, wraplength=70)
delete_reservation_button.pack(side=tk.LEFT)

# Creazione del frame per la lista delle prenotazioni
reservation_frame = tk.Frame(root)
reservation_frame.pack(side=tk.LEFT, fill=tk.Y)

# Creazione del canvas
canvas = tk.Canvas(root, width=horizontal_elements * element_size, height=vertical_elements * element_size)
canvas.pack()

if __name__ == "__main__":

    if init():

        # TODO: This is just a test. Remove it when the GUI is implemented
        # reservations.append(Reservation("pippo", 4))  
        # reservations.append(Reservation("pluto", 2))
        # reservations.append(Reservation("paperino", 6))
        # reservations.append(Reservation("banana", 12))
        # reservations.append(Reservation("cacca", 15))
        # reservations.append(Reservation("topolino", 3))

        # chairs_assignement()
        draw_tables()

        root.mainloop()

    else:
        print("Errore durante l'inizializzazione delle variabili.")
