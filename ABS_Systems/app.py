from flask import Flask, render_template, request, redirect, url_for, session, flash
import pyodbc
import random

app = Flask(__name__)
app.secret_key = 'abs_banking_2026_secure'

# --- DATABASE CONNECTION ---
# Use r'SERVER_NAME\INSTANCE' if using SQL Express
def get_db():
    conn_str = (
        r'DRIVER={SQL Server};'
        r'SERVER=DESKTOP-IL1BJ79\SQLEXPRESS;' # Change '.' to your PC Name if it fails
        r'DATABASE=ABS_Banking;'
        r'Trusted_Connection=yes;'
    )
    return pyodbc.connect(conn_str)

# --- MODULE 1: AUTHENTICATION (SRS 3.1) ---
@app.route('/')
def login():
    return render_template('login.html')

@app.route('/auth', methods=['POST'])
def auth():
    username = request.form['username']
    password = request.form['password']
    conn = get_db()
    user = conn.execute("SELECT * FROM Users WHERE Username=? AND Password=?", (username, password)).fetchone()
    if user:
        session['user_id'] = user.UserID
        session['username'] = user.Username
        return redirect(url_for('dashboard'))
    flash("Invalid Credentials!")
    return redirect(url_for('login'))

# --- MODULE 2: REGISTRATION (NEW USER SETUP) ---
@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/signup', methods=['POST'])
def signup():
    username = request.form['username']
    password = request.form['password']
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION")
        # Create User
        cursor.execute("INSERT INTO Users (Username, Password, CreditScore) VALUES (?, ?, 700)", (username, password))
        new_user = cursor.execute("SELECT UserID FROM Users WHERE Username=?", (username,)).fetchone()
        # Provision Account (Start with $1000)
        acc_num = f"ABS-{random.randint(10000, 99999)}"
        cursor.execute("INSERT INTO Accounts (UserID, AccountNumber, Balance) VALUES (?, ?, 1000.00)", (new_user.UserID, acc_num))
        conn.commit()
        flash("Account Created Successfully! Please Login.")
        return redirect(url_for('login'))
    except Exception as e:
        conn.rollback()
        flash(f"Error: {str(e)}")
        return redirect(url_for('register'))

# --- MODULE 3: DASHBOARD ---
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    conn = get_db()
    acc = conn.execute("SELECT * FROM Accounts WHERE UserID=?", (session['user_id'],)).fetchone()
    txs = conn.execute("SELECT TOP 5 * FROM Transactions WHERE SenderID=? ORDER BY Timestamp DESC", (session['user_id'],)).fetchall()
    return render_template('dashboard.html', acc=acc, txs=txs)

# --- MODULE 4: MONEY TRANSFER (ACID COMPLIANT) ---
@app.route('/transfer', methods=['GET', 'POST'])
def transfer():
    if 'user_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        target = request.form['target_acc']
        amount = float(request.form['amount'])
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute("BEGIN TRANSACTION")
            sender = cursor.execute("SELECT Balance FROM Accounts WHERE UserID=?", (session['user_id'],)).fetchone()
            if sender.Balance < amount:
                flash("Insufficient Balance!")
            else:
                cursor.execute("UPDATE Accounts SET Balance = Balance - ? WHERE UserID=?", (amount, session['user_id']))
                cursor.execute("INSERT INTO Transactions (SenderID, ReceiverAccount, Amount, TransactionType) VALUES (?, ?, ?, 'External')", (session['user_id'], target, amount))
                conn.commit()
                flash(f"Successfully transferred ${amount}")
        except:
            conn.rollback()
            flash("Transaction Failed.")
        return redirect(url_for('dashboard'))
    return render_template('transfer.html')

# --- MODULE 5: QUICK LOAN (SRS 3.3) ---
@app.route('/apply_loan', methods=['GET', 'POST'])
def apply_loan():
    if 'user_id' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        amount = float(request.form['amount'])
        conn = get_db()
        user = conn.execute("SELECT CreditScore FROM Users WHERE UserID=?", (session['user_id'],)).fetchone()
        if user.CreditScore >= 700:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Loans (UserID, Amount, Status, RemainingBalance) VALUES (?, ?, 'APPROVED', ?)", (session['user_id'], amount, amount))
            cursor.execute("UPDATE Accounts SET Balance = Balance + ? WHERE UserID=?", (amount, session['user_id']))
            conn.commit()
            flash("Instant Loan Approved and Credited!")
        else:
            flash("Rejected: Credit Score below 700.")
        return redirect(url_for('dashboard'))
    return render_template('loan.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)