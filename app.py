from flask import Flask,request,jsonify,session
from werkzeug.security import generate_password_hash,check_password_hash
from flask_cors import CORS 
import json
import os
import hashlib


app=Flask(__name__)


app.secret_key='anshikaisthebestever'
CORS(app,supports_credentials=True,origins='http://localhost:5500')




DATA_FILE='expenses.json'
USERS_FILE='users.json'
def load_expenses():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE,'r') as f:
        return json.load(f)
def save_expenses(expenses):
    with open(DATA_FILE,'w') as f:
        json.dump(expenses,f,indent=4)

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE,'r') as f:
        return json.load(f)
def save_data(data):
    with open(DATA_FILE,'w') as f:
        json.dump(data,f,indent=4)

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE,'r') as f:
        return json.load(f)
def save_users(users):
    with open(USERS_FILE,'w') as f:
        json.dump(users,f,indent=4)


@app.route('/signup',methods=['POST'])
def signup():
    user_data=request.json
    username=user_data.get('username')
    password=user_data.get('password')

    if not username or not password:
        return jsonify({"error":"Username and password required"}),400
    
    users=load_users()
    if any(user['username']==username for user in users):
        return jsonify({'error':"Username already exists"}),400
    hashed_pw=generate_password_hash(password)
    users.append({'username':username,'password':hashed_pw,'expenses':[]})
    save_users(users)
    session['username']=username
    return jsonify({"message":"User registered successfully"}),201

    

@app.route('/login',methods=['POST'])
def login():
    
    user_data=request.json
    username=user_data.get('username')
    password=user_data.get('password')
    print("logged attempt")
    if not username or not password:
        return jsonify({"error":"Username and password required"}),400
    
    users=load_users()
    for user in users:
     if user['username']==username:
        if check_password_hash(user['password'],password):
           session['username']=username   #save username in session
           print("setting for",username)
           print("session now",dict(session))
           return jsonify({'message':'Login successful','username':username}),200
          
    
    
        else:
          return jsonify({'error':'Invalid credentials'}),401
    return jsonify({'error':'User not found'}),404



@app.route('/expenses', methods=['GET'])
def get_expenses():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    username = session['username']
    users = load_users()
    
    for user in users:
        if user['username'] == username:
            return jsonify(user.get('expenses', []))
    
    return jsonify([])  # default empty list



@app.route('/expenses', methods=['POST'])
def add_expense():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.json
    username = session['username']
    users = load_users()

    for user in users:
        if user['username'] == username:
            new_id = max([e['id'] for e in user.get('expenses', [])], default=0) + 1
            data['id'] = new_id
            user.setdefault('expenses', []).append(data)
            save_users(users)
            return jsonify({'message': 'Expense added'}), 201
    
    return jsonify({'error': 'User not found'}), 404

@app.route('/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    updated = request.json
    username = session['username']
    users = load_users()

    for user in users:
        if user['username'] == username:
            for exp in user.get('expenses', []):
                if exp['id'] == expense_id:
                    exp.update(updated)
                    save_users(users)
                    return jsonify({'message': 'Expense updated'})
            return jsonify({'error': 'Expense not found'}), 404



@app.route('/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    username = session['username']
    users = load_users()

    for user in users:
        if user['username'] == username:
            user['expenses'] = [e for e in user.get('expenses', []) if e['id'] != expense_id]
            save_users(users)
            return jsonify({'message': 'Expense deleted'})
    return jsonify({'error': 'User not found'}), 404

@app.route('/total',methods=['GET'])
def show_total():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    username = session['username']
    users = load_users()

    for user in users:
        if user['username'] == username:
            total = sum(exp['amount'] for exp in user.get('expenses', []))
            return jsonify({'total': total})
    
    return jsonify({'total': 0})

@app.route('/check-login',methods=['GET'])
def check_login():
    print("session contents",session)
    if 'username' in session:
        return jsonify({"logged_in":True,"username":session['username']})
    return jsonify({"logged_in":False}),401


@app.route('/logout',methods=['POST'])
def logout():
    session.pop('username',None)   #remove
    return jsonify({'message':'Logged out successfully'})


@app.route('/savings',methods=['POST'])
def create_savings_goal():
    if 'username' not in session:
        return jsonify({'error':'Unauthorized'}),401
    
    data=request.json
    
    username=session['username']

    users=load_users()
    for user in users:
       if user['username']==session['username']:
        goal_id = max([g['id'] for g in user.get('savings', [])], default=0) + 1
        new_goal = {
            'id': goal_id,
            'name': data.get('name'),  # e.g., "Vacation"
            'target_amount': data.get('target_amount'),
            'current_amount': 0,
            'deadline': data.get('deadline'),  # YYYY-MM-DD
            'recurring': data.get('recurring'),  # monthly/weekly/none
            'deposits': []  # list of {amount, date}
        }
        user.setdefault('savings', []).append(new_goal)
        save_users(users)
        return jsonify({'message': 'Savings goal created'}), 201

    return jsonify({'error': 'User not found'}), 404
                
@app.route('/savings',methods=['GET'])
def get_savings():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    username = session['username']
    users = load_users()
    for user in users:
        if user['username'] == username:
            return jsonify(user.get('savings', []))
    
    return jsonify([])  

@app.route('/savings/<int:goal_id>/deposit', methods=['POST'])
def add_savings(goal_id):
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.json
    amount = data.get('amount')
    date = data.get('date')

    users = load_users()
    for user in users:
        if user['username'] == session['username']:
            for goal in user.get('savings', []):
                if goal['id'] == goal_id:
                    goal['current_amount'] += amount
                    goal['deposits'].append({'amount': amount, 'date': date})
                    save_users(users)
                    return jsonify({'message': 'Deposit added'}), 200
    
    return jsonify({'error': 'Goal not found'}), 404
    



if __name__=='__main__':
    app.run(debug=True,host='localhost',port=5000)
    

