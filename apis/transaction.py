from flask import request, session, redirect, render_template
from config import app, mysql
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

@app.route('/dashboard')
@login_required
def dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT balance FROM users WHERE id=%s", (session['user_id'],))
    balance = cur.fetchone()[0]
    cur.close()
    return render_template('dashboard.html', balance=balance)

@app.route('/deposit', methods=['GET', 'POST'])
@login_required
def deposit():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        cur = mysql.connection.cursor()
        cur.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, session['user_id']))
        cur.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, 'Deposit', %s)", (session['user_id'], amount))
        mysql.connection.commit()
        cur.close()
        return redirect('/dashboard')
    return render_template('deposit.html')

@app.route('/withdraw', methods=['GET', 'POST'])
@login_required
def withdraw():
    if request.method == 'POST':
        amount = float(request.form['amount'])
        cur = mysql.connection.cursor()
        cur.execute("SELECT balance FROM users WHERE id=%s", (session['user_id'],))
        balance = cur.fetchone()[0]
        if balance >= amount:
            cur.execute("UPDATE users SET balance = balance - %s WHERE id=%s", (amount, session['user_id']))
            cur.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, 'Withdraw', %s)", (session['user_id'], amount))
            mysql.connection.commit()
            cur.close()
            return redirect('/dashboard')
        else:
            cur.close()
            return "Insufficient Balance"
    return render_template('withdraw.html')

@app.route('/transactions')
@login_required
def transactions():
    cur = mysql.connection.cursor()
    cur.execute("SELECT type, amount, date FROM transactions WHERE user_id=%s ORDER BY date DESC", (session['user_id'],))
    transaction_history = cur.fetchall()
    cur.close()
    return render_template('transaction_history.html', transactions=transaction_history)
