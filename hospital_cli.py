"""
Super Simple Hospital Management CLI (Python + MongoDB)
------------------------------------------------------
A minimal command-line demo for managing basic hospital data.
Supports Create, Read, Update, Delete for: Departments, Doctors, Patients.

Setup:
1. Install MongoDB and start it (brew services start mongodb-community@7.0)
2. Install pymongo → python3 -m pip install pymongo
3. Run → python3 hospital_cli.py
"""

from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
import os

# MongoDB connection
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017')
client = MongoClient(MONGO_URI)
db = client['hospital_cli_db']

# Collections
cols = {
    'departments': db.departments,
    'doctors': db.doctors,
    'patients': db.patients
}

# Helpers
def oid(s):
    try: return ObjectId(s)
    except: return None

def create(col, data):
    return cols[col].insert_one(data).inserted_id

def read(col):
    for d in cols[col].find():
        print(d)

def update(col, _id, field, value):
    if cols[col].update_one({'_id': oid(_id)}, {'$set': {field: value}}).matched_count:
        print('Updated')
    else:
        print('Not found')

def delete(col, _id):
    if cols[col].delete_one({'_id': oid(_id)}).deleted_count:
        print('Deleted')
    else:
        print('Not found')

# CRUD wrappers
def add_dept():
    n = input('Dept name: ')
    d = input('Desc: ')
    print('ID:', create('departments', {'name': n, 'desc': d, 'created': datetime.utcnow()}))

def add_doc():
    n = input('Doctor name: ')
    dept = input('Dept id (optional): ')
    print('ID:', create('doctors', {'name': n, 'dept': oid(dept) if dept else None, 'created': datetime.utcnow()}))

def add_patient():
    n = input('Patient name: ')
    a = input('Age: ')
    print('ID:', create('patients', {'name': n, 'age': a, 'created': datetime.utcnow()}))

# Menu
MENU = {
    '1': ('Add Dept', add_dept),
    '2': ('Add Doc', add_doc),
    '3': ('Add Patient', add_patient),
    '4': ('List Depts', lambda: read('departments')),
    '5': ('List Docs', lambda: read('doctors')),
    '6': ('List Patients', lambda: read('patients')),
    '7': ('Update', None),
    '8': ('Delete', None),
    '0': ('Exit', None)
}

def menu():
    print('\n--- Hospital CLI ---')
    for k,v in MENU.items(): print(f'{k}. {v[0]}')

def main():
    while True:
        menu()
        c = input('> ').strip()
        if c == '0': break
        if c in MENU and MENU[c][1]: MENU[c][1]()
        elif c == '7':
            col = input('Entity (departments/doctors/patients): ')
            _id = input('ID: ')
            f = input('Field: ')
            v = input('Value: ')
            update(col, _id, f, v)
        elif c == '8':
            col = input('Entity: ')
            _id = input('ID: ')
            delete(col, _id)
        else:
            print('Invalid')

if __name__ == '__main__':
    main()

