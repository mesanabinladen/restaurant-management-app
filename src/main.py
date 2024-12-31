import json
import os
import tkinter as tk

def assegnazione_posti(tavoli, prenotazioni):
    prenotazioni.sort(reverse=True, key=lambda x: x['numero_persone'])
    tavoli.sort(reverse=True, key=lambda x: x['chairs'])
    
    assegnazioni = []
    
    for prenotazione in prenotazioni:
        gruppo_assegnato = False
        for tavolo in tavoli:
            if tavolo['chairs'] >= prenotazione['numero_persone']:
                assegnazioni.append({'tavolo': tavolo['id'], 'prenotazione': prenotazione['id']})
                tavolo['chairs'] -= prenotazione['numero_persone']
                gruppo_assegnato = True
                break
        if not gruppo_assegnato:
            print(f"Non è possibile soddisfare la prenotazione {prenotazione['id']} senza spezzare il gruppo.")
    
    return assegnazioni

def aggiungi_gruppo(tavoli, prenotazioni, nuovo_gruppo):
    for tavolo in tavoli:
        if tavolo['chairs'] >= nuovo_gruppo['numero_persone']:
            tavolo['chairs'] -= nuovo_gruppo['numero_persone']
            prenotazioni.append({'id': tavolo['id'], 'numero_persone': nuovo_gruppo['id']})
            return prenotazioni
    
    min_spostamenti = float('inf')
    tavolo_selezionato = None
    
    for tavolo in tavoli:
        posti_necessari = nuovo_gruppo['numero_persone'] - tavolo['chairs']
        if posti_necessari > 0 and posti_necessari < min_spostamenti:
            min_spostamenti = posti_necessari
            tavolo_selezionato = tavolo
    
    if tavolo_selezionato:
        tavolo_selezionato['chairs'] -= nuovo_gruppo['numero_persone']
        prenotazioni.append({'id': tavolo_selezionato['id'], 'numero_persone': nuovo_gruppo['id']})
    
    return prenotazioni

def visualizza_tavoli(tavoli):
    root = tk.Tk()
    root.title("Mappa dei Tavoli")

    canvas = tk.Canvas(root, width=800, height=600)
    canvas.pack()

    for tavolo in tavoli:
        x, y, w, h = tavolo['x'], tavolo['y'], tavolo['width'], tavolo['height']
        canvas.create_rectangle(x, y, x + w, y + h, fill="brown")
        canvas.create_text(x + w/2, y + h/2, text=f"ID: {tavolo['id']}\nPosti: {tavolo['chairs']}", fill="white")

    for prenotazione in prenotazioni: 
        tavolo_id = prenotazione['id'] 
        numero_persone = prenotazione['numero_persone'] 
        tavolo = next(t for t in tavoli if t['id'] == tavolo_id) 
        x, y, w, h = tavolo['x'], tavolo['y'], tavolo['width'], tavolo['height'] 
        
        for i in range(numero_persone): 
            offset_x = (i % w) * 10 
            offset_y = (i // w) * 10 
            canvas.create_rectangle(x + offset_x, y + h + offset_y, x + offset_x + 10, y + h + offset_y + 10, fill="red")
    
    root.mainloop()

if __name__ == "__main__":

    config_path = os.path.join(os.path.dirname(__file__), 'tables.json')
    with open(config_path) as f:
        tavoli = json.load(f)
    
    prenotazioni = [
        {'id': 1, 'numero_persone': 4},
        {'id': 2, 'numero_persone': 2},
        {'id': 3, 'numero_persone': 6},
    ]
    
    assegnazioni = assegnazione_posti(tavoli, prenotazioni)
    print("Assegnazioni iniziali:", assegnazioni)
    
    nuovo_gruppo = {'id': 4, 'numero_persone': 3}
    prenotazioni = aggiungi_gruppo(tavoli, prenotazioni, nuovo_gruppo)
    print("Assegnazioni dopo aggiunta nuovo gruppo:", prenotazioni)
    
    visualizza_tavoli(tavoli)
