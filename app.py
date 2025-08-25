from flask import Flask
import sys
import os

# Ensure 'apis' module is found
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import app
import apis.auth
import apis.transaction

if __name__ == '__main__':
    app.run(debug=True)
