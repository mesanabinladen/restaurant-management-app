# Gestione tavoli

## Struttura e installazione

La cartella `restaurant-management-app` è il progetto completo. `__init__.py`
espone `plan_tables` e `load_tables` per l’importazione dal server.
Puoi copiare la cartella accanto a `server.py`, oppure installarla
nell’ambiente Python del server con

```sh
python3 -m pip install -e /percorso/restaurant-management-app
```

Per l’avvio locale puoi entrare nella cartella ed eseguire `python3 main.py`.
Non sono richieste librerie esterne per il pianificatore. La GUI richiede
Tkinter disponibile nell’installazione Python.

## Integrazione con applicazione esterna

Copia la cartella come sottopacchetto della tua applicazione. Il nome Python
della cartella deve essere un identificatore valido, per esempio
`restaurant-management-app`.

```python
from restaurant-management-app import plan_tables

prenotazioni = [
    {"id": "p101", "number_of_people": 6, "table_id": 4},
    {"id": "p102", "number_of_people": 8},
]
piano = plan_tables(prenotazioni, unavailable=[7])
# Restituisci piano come JSON dalla tua route.
```

Passa gli ID e le assegnazioni precedenti dal database a ogni chiamata.
`table_id` è facoltativo e può essere null. Gli ID delle prenotazioni sono
stringhe univoche, quelli dei tavoli interi positivi. Il pianificatore non
modifica gli input e non salva nulla. Il server decide quando persistere
`assignments` e gestisce eventuali richieste concorrenti.

La risposta contiene:

- `assignments` mappa ID prenotazione → ID tavolo oppure null.
- `tables` piantina con coordinate originali, disponibilità, occupazione,
  posti liberi e ID delle prenotazioni associate.
- `unassigned` e `moved` elenchi di ID prenotazione. Un gruppo prima
  assegnato e ora senza posto compare anche in `moved`.
- `optimal` indica se la ricerca ha dimostrato l’ottimalità. `states` conta
  gli stati esplorati.

Ogni gruppo occupa un solo tavolo. Più gruppi possono condividere un tavolo
entro la capienza. L’ordine degli obiettivi è minimizzare il numero di gruppi
senza posto, poi le assegnazioni precedenti cambiate, poi la somma delle
priorità dei tavoli. Valori inferiori di `room_priority` e `table_priority`
indicano una preferenza maggiore; se assenti, il bar e i tavoli più capienti
mantengono la precedenza predefinita. La ricerca ha un limite di 50.000 stati,
configurabile con `max_states`. Se il limite viene raggiunto viene restituito
il miglior piano trovato con `optimal=False`.

Per cambiare piantina passa `tables=lista_di_dizionari`. La capienza proviene
da `chairs`; l’occupazione viene calcolata dai coperti assegnati, non dalla
configurazione dei tavoli. Le prenotazioni fornite devono appartenere allo
stesso servizio e includere tutti i gruppi da considerare. `unavailable`
contiene gli ID dei tavoli chiusi. È supportato anche il campo
`available=False` nella piantina. Per ogni tavolo si possono inoltre passare
`room_priority` e `table_priority`, interi non negativi usati per ordinare
prima le sale e poi i tavoli al loro interno.

## Avvio locale

```sh
python3 main.py
python3 main.py --headless reservations.json
python3 main.py --headless - < reservations.json
python3 -m unittest test_planner
```

Il file headless contiene una lista JSON di prenotazioni nel formato sopra.
L’avvio senza opzioni apre la GUI Tkinter precedente, che conserva il proprio
flusso locale e non usa il nuovo ottimizzatore. L’integrazione server deve
chiamare `plan_tables`. Il percorso predefinito della piantina è relativo al
modulo; per la CLI è disponibile anche `--tables`.
