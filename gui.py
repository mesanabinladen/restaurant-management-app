import json
import os
import tkinter as tk
from datetime import datetime
if __package__:
    from .Classes.reservation import Reservation
    from .Classes.table import Table
else:
    from Classes.reservation import Reservation
    from Classes.table import Table

# Funzione per salvare lo stato delle prenotazioni in un file JSON
def save_reservations():
    if not os.path.exists('history'):
        os.makedirs('history')
    
    today = datetime.today().strftime('%Y-%m-%d')
    filename = f'history/reservations_{today}.json'
    
    total_first_courses = sum(res.first_courses for res in reservations)
    total_second_courses = sum(res.second_courses for res in reservations)
    total_completes = sum(res.completes for res in reservations) + total_first_courses + total_second_courses

    reservations_data = {
        'total_first_courses': total_first_courses,
        'total_second_courses': total_second_courses,
        'total_completes': total_completes,
        'reservations': [
            {   'name': res.name,
                'first_courses': res.first_courses,
                'second_courses': res.second_courses,
                'completes': res.completes,
                'table_id': res.table_id,
                'color': res.color,
                'element_size': res.element_size,
                'paid': res.paid
            }
            for res in reservations
        ]
    }
    with open(filename, 'w') as f:
        json.dump(reservations_data, f, indent=4)


def cancel(dialog):
    dialog.destroy()

def focus_and_center_dialog(dialog):
    # Imposta la finestra di dialogo in modo che blocchi le interazioni con il resto dell'interfaccia
    dialog.grab_set()
    dialog.focus_set()
    dialog.transient(root)
    
    # Posiziona la finestra di dialogo al centro della finestra principale
    root.update_idletasks()
    dialog_width = dialog.winfo_width()
    dialog_height = dialog.winfo_height()
    root_width = root.winfo_width()
    root_height = root.winfo_height()
    root_x = root.winfo_x()
    root_y = root.winfo_y()
    dialog_x = root_x + (root_width // 2) - (dialog_width // 2)
    dialog_y = root_y + (root_height // 2) - (dialog_height // 2)
    dialog.geometry(f"+{dialog_x}+{dialog_y}")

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
    for table in [t for t in tables if t.available]:
        if table.free_chairs >= new_reservation.number_of_people:
            new_reservation.add_to_table(table)
            seated = True 
            break
    
    if not seated:
        min_movements = float('inf')
        table_selected = None
        
        for table in [t for t in tables if t.available]:
            needed_chairs = table.chairs - new_reservation.number_of_people
            if needed_chairs > 0 and needed_chairs < min_movements:
                min_movements = needed_chairs
                table_selected = table
        
        if table_selected:
            new_reservation.add_to_table(table_selected)
            seated = True

    if seated:
        colors.remove(new_reservation.color)
        reservations.append(new_reservation) 
        draw_tables()
    else:
        tk.messagebox.showerror("Errore", f"Non è possibile soddisfare la prenotazione {new_reservation.name} senza spezzare il gruppo.")

def modify_table_availability(table):
    dialog = tk.Toplevel(root)
    dialog.title("Rimuovi tavolo" if table.available else "Riaggiungi tavolo")

    tk.Label(dialog, text=f"Sei sicuro di voler {'rimuovere' if table.available else 'riaggiungere'} il tavolo {table.id}?", font=large_font).grid(row=0, column=0, columnspan=2)

    def ok():
        table.available = not table.available 
        draw_tables()
        dialog.destroy()

    tk.Button(dialog, text="Annulla", command=lambda: cancel(dialog), font=large_font).grid(row=2, column=0, columnspan=2, sticky="w")
    tk.Button(dialog, text="Ok", command=ok, font=large_font).grid(row=2, column=1, columnspan=2, sticky="e")
    
    focus_and_center_dialog(dialog)

# Funzione per gestire il clic sul canvas
def on_canvas_click(event):
    for table in tables:
        x, y, w, h = table.x, table.y, table.width, table.height
        if x <= event.x <= x + w and y <= event.y <= y + h:
            if table.occupied == 0:
                modify_table_availability(table)    
            else:
                tk.messagebox.showerror("Errore", "Il tavolo non può essere rimosso perché è occupato.")
            break

def draw_tables():
    """
    Displays a map of tables and reservations in a Tkinter window.

    Args:
        tables (list): List of dictionaries containing information about the tables.
    """
    canvas.delete("all")
    update_hmi()

    for table in tables:
        
        table.draw(canvas)
									  
        matching_reservations = [res for res in reservations if res.table_id == table.id]
							
        chair_number = 0
        for res in matching_reservations:            
            chair_number = res.draw_on_table(canvas, table, chair_number)

def remove_reservation_dialog():
    dialog = tk.Toplevel(root)
    dialog.title("Rimuovi Prenotazione")

    tk.Label(dialog, text="Seleziona Prenotazione:", font=large_font).grid(row=0, column=0)

    # Ottieni i nomi delle prenotazioni attuali
    reservation_names = [f"{res.name} - {res.number_of_people}" for res in reservations]
    selected_name = tk.StringVar(dialog)
    selected_name.set(reservation_names[0] if reservation_names else "")

    # Crea il menu a tendina
    name_menu = tk.OptionMenu(dialog, selected_name, *reservation_names)
    name_menu.config(font=large_font)
    # Cambia il font del menu a tendina associato
    menu = name_menu.nametowidget(name_menu.menuname)
    menu.config(font=large_font)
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

    tk.Button(dialog, text="Annulla", command=lambda: cancel(dialog), font=large_font).grid(row=1, column=0, columnspan=2, sticky="w")
    tk.Button(dialog, text="Rimuovi", command=submit, font=large_font).grid(row=1, column=1, columnspan=2, sticky="e")
    focus_and_center_dialog(dialog)

def validate_natural_number(P):
    if P.isdigit() or P == "":
        return True
    else:
        return False

def add_reservation_dialog():
    dialog = tk.Toplevel(root)
    dialog.title("Aggiungi Prenotazione")

    tk.Label(dialog, text="Nome:", font=large_font).grid(row=0, column=0)
    name_entry = tk.Entry(dialog, font=large_font)
    name_entry.grid(row=0, column=1)

    tk.Label(dialog, text="Solo primo:", font=large_font).grid(row=1, column=0)
    first_courses = tk.Entry(dialog, font=large_font,validate="key", validatecommand=vcmd)
    first_courses.grid(row=1, column=1)

    tk.Label(dialog, text="Solo secondo:", font=large_font).grid(row=2, column=0)
    second_courses = tk.Entry(dialog, font=large_font, validate="key", validatecommand=vcmd)
    second_courses.grid(row=2, column=1)
        
    tk.Label(dialog, text="Completi:", font=large_font).grid(row=3, column=0)
    complete_courses = tk.Entry(dialog, font=large_font)
    complete_courses.grid(row=3, column=1)

    def submit():
        name = name_entry.get()
        if any(res.name == name for res in reservations):
            tk.messagebox.showerror("Errore", "Il nome della prenotazione deve essere univoco.")
        else:
            try:

                first = int(first_courses.get()) if first_courses.get() else 0
                second = int(second_courses.get()) if second_courses.get() else 0
                complete = int(complete_courses.get()) if complete_courses.get() else 0

                number_of_people = first + second + complete 
                if name and number_of_people > 0:
                    add_reservation(Reservation(
                        name=name, 
                        first_courses=first, 
                        second_courses=second, 
                        completes=complete, 
                        color=colors[0], 
                        element_size=element_size))
                    
                    dialog.destroy()
                else:
                    tk.messagebox.showerror("Errore", "Inserisci un nome valido e un numero di persone maggiore di 0.")
            except ValueError:
                tk.messagebox.showerror("Errore", "Inserisci un numero valido di persone.")

    tk.Button(dialog, text="Annulla", command=lambda: cancel(dialog), font=large_font).grid(row=4, column=0, columnspan=2, sticky="w")
    tk.Button(dialog, text="Aggiungi", command=submit, font=large_font).grid(row=4, column=1, columnspan=2, sticky="e")
    focus_and_center_dialog(dialog)

# Funzione per aggiornare la lista delle prenotazioni
def update_reservation_list():
    for widget in reservation_frame.winfo_children():
        widget.destroy()
    
    for res in reservations:
        res_frame = tk.Frame(reservation_frame)
        res_frame.pack(fill=tk.X, pady=2)

        color_canvas = tk.Canvas(res_frame, width=20, height=20)
        color_canvas.create_rectangle(0, 0, 20, 20, fill=res.color)
        color_canvas.grid(row=0, column=0, padx=5)

        res_label = tk.Label(res_frame, text=res.name)
        res_label.grid(row=0, column=1, padx=5)

        first_label = tk.Label(res_frame, text=f"Primi: {res.first_courses}")
        first_label.grid(row=0, column=2, padx=5)

        second_label = tk.Label(res_frame, text=f"Secondi: {res.second_courses}")
        second_label.grid(row=0, column=3, padx=5)

        complete_label = tk.Label(res_frame, text=f"Completi: {res.completes}")
        complete_label.grid(row=0, column=4, padx=5)

        paid_var = tk.BooleanVar(value=res.paid)
        paid_checkbutton = tk.Checkbutton(res_frame, text="Pagato", variable=paid_var)
        paid_checkbutton.grid(row=0, column=5, padx=5)

    save_reservations()


# Funzione per aggiornare lo stato del pulsante di rimozione
def update_hmi():
    if reservations:
        delete_reservation_button.config(state=tk.NORMAL)
    else:
        delete_reservation_button.config(state=tk.DISABLED)

    if len(colors) > 0:
        add_reservation_button.config(state=tk.NORMAL)
    else:
        add_reservation_button.config(state=tk.DISABLED)

    update_reservation_list()

# Funzione per caricare le prenotazioni dal file JSON
def load_reservations():
    today = datetime.today().strftime('%Y-%m-%d')
    filename = f'history/reservations_{today}.json'
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            data = json.load(f)
            reservations_list = data.get('reservations', [])
            return [Reservation(**res) for res in reservations_list]
    return []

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
            Table(**{**t, "occupied": 0}, element_size=element_size) for t in tables_dict
        ]
        global reservations
        reservations = load_reservations()

        return True

    return False

# start program
# Inizializzazione delle variabili
reservations = []
tables = None
colors = [
    "red", "blue", "green", "purple", "orange", "pink", "yellow", "cyan", "magenta", "lime",
    "indigo", "violet", "gold", "silver", "teal", "navy", "coral", "salmon", "khaki", "plum", 
    "azure", "ivory", "lavender", "maroon", "olive", "orchid", "sienna", "tan", "thistle", "wheat"
] 

# Dimensione di una unità minima del quadrato
element_size = 20 
vertical_elements = 40
horizontal_elements = 50

# Definisci un font più grande
large_font = ("Helvetica", 24)

def run():
    global root, vcmd, reservation_frame, canvas
    global add_reservation_button, delete_reservation_button
    import tkinter.messagebox
    # Creazione della finestra Tkinter
    root = tk.Tk()
    root.title("Santuario di Conche - Mappa dei tavoli e delle prenotazioni")

    # Funzione per validare l'input dell'utente
    vcmd = (root.register(validate_natural_number), '%P')

    # Creazione del frame per i pulsanti
    button_frame = tk.Frame(root)
    button_frame.pack(side=tk.TOP, fill=tk.X)

    # Aggiungi il pulsante per aprire la finestra di dialogo
    add_reservation_button = tk.Button(button_frame, text="Aggiungi Prenotazione", command=add_reservation_dialog, width=10, height=2, wraplength=200, font=large_font)
    add_reservation_button.pack(side=tk.LEFT)

    # Aggiungi il pulsante per aprire la finestra di dialogo
    delete_reservation_button = tk.Button(button_frame, text="Rimuovi Prenotazione", command=remove_reservation_dialog, width=10, height=2, wraplength=200, font=large_font)
    delete_reservation_button.pack(side=tk.LEFT)

    # Creazione del frame per la lista delle prenotazioni
    reservation_frame = tk.Frame(root)
    reservation_frame.pack(side=tk.LEFT, fill=tk.Y)

    # Creazione del canvas
    canvas = tk.Canvas(root, width=horizontal_elements * element_size, height=vertical_elements * element_size)
    canvas.pack()
    canvas.bind("<Button-1>", on_canvas_click)

    if init():
        # Rebuild occupancy from saved assignments.
        by_id = {table.id: table for table in tables}
        for res in reservations:
            if res.table_id in by_id:
                by_id[res.table_id].occupied += res.number_of_people
        draw_tables()
        root.mainloop()


if __name__ == "__main__":
    run()
