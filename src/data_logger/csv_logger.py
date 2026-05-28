import csv
import os

def initialize_csv(file_name):
    file_exists = os.path.isfile(file_name)

    if not file_exists:
        with open(file_name, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["timestamp", "temperature", "pressure", "vibration"])

def log_data(file_name, row):
    with open(file_name, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(row)