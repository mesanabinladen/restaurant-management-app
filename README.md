# Restaurant Management App

This project is a Python application for managing a restaurant's seating arrangements using a graphical user interface (GUI) built with Tkinter.

## Project Structure

```
restaurant-management-app
├── src
│   ├── main.py               # Entry point of the application
│   ├── gui
│   │   └── main_window.py    # Defines the main window and GUI layout
│   ├── models
│   │   └── table.py          # Represents a table in the restaurant
│   ├── controllers
│   │   └── table_controller.py # Handles logic for managing tables
├── requirements.txt          # Lists project dependencies
└── README.md                 # Documentation for the project
```

## Features

- Manage seating arrangements for customers.
- Add, remove, and update table information.
- Visual representation of tables and their seating status.

## Setup Instructions

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/restaurant-management-app.git
   ```
2. Navigate to the project directory:
   ```
   cd restaurant-management-app
   ```
3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

To run the application, execute the following command:
```
python src/main.py
```

This will launch the Tkinter GUI, allowing you to manage the restaurant's seating arrangements.