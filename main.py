from flask import Flask, render_template, request, g, session, redirect
import sqlite3 as sql
import hashlib


def get_users(sf):
    users = []
    for row in sf:
        user = []
        for field in row:
            user.append(field)
        users.append(user)
    return users


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sql.connect('newdb.db')
        check_and_update_database(db)
    return db


def check_and_update_database(db):
    cursor = db.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='appoinments'")
    if not cursor.fetchone():
        cursor.execute('''CREATE TABLE appoinments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                master_id INTEGER NOT NULL,
                service_id INTEGER NOT NULL,
                appointment_date DATE,
                appointment_time TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES users (id),
                FOREIGN KEY (master_id) REFERENCES users (id),
                FOREIGN KEY (service_id) REFERENCES services_list (id))''')
    cursor.execute("PRAGMA table_info(services_list)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'description' not in columns:
        cursor.execute("ALTER TABLE services_list ADD COLUMN description TEXT")
    db.commit()


app = Flask(__name__)
app.config['SESSION_PERMANENT'] = False
app.secret_key = 'super secret key'


@app.route('/', methods=['GET', 'POST'])
def main():
    if 'user' in session:
        user = session.get('user')
    else:
        user = ''
    return render_template('index.html', user=user)


@app.route('/login_user/', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        user = session.get('user')
        return render_template('login_user.html', id='1')
    else:
        if request.method == 'POST':
            login1 = request.form.get("login", "")
            password1 = request.form.get("password1", "")
            hash_object1 = hashlib.md5(password1.encode())
            query = """SELECT id FROM users WHERE login = ? AND password = ?"""
            db = get_db()
            cursor = db.cursor()
            cursor.execute(query, (login1, hash_object1.hexdigest()))
            id_result = cursor.fetchone()
            if id_result and id_result[0] > 0:
                query = '''SELECT * FROM users WHERE login = ? AND password = ?'''
                cursor.execute(query, (login1, hash_object1.hexdigest()))
                user_data = cursor.fetchone()
                user = {
                    'id': user_data[0],
                    'email': user_data[1],
                    'nickname': user_data[2],
                    'login': user_data[3],
                    'role': user_data[5]
                }
                session['user'] = user
                return render_template('login_user.html', id='1')
            else:
                return render_template('login_user.html', id='error')
        return render_template('login_user.html', id='')


@app.route('/reg_user/', methods=['GET', 'POST'])
def index():
    if 'user' in session:
        return render_template('login_user.html', id='1')
    if request.method == 'POST':
        name = request.form.get("nickname", "")
        email = request.form.get("email", "")
        login = request.form.get("login", "")
        pass1 = request.form.get("password1", "")
        pass2 = request.form.get("password2", "")
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        email_exists = cursor.fetchone()
        cursor.execute("SELECT id FROM users WHERE login = ?", (login,))
        login_exists = cursor.fetchone()
        if not all([name, email, login, pass1, pass2]):
            return render_template('reg_user.html', ret='Неполн')
        elif pass1 != pass2:
            return render_template('reg_user.html', ret='Ошибка')
        elif email_exists or login_exists:
            return render_template('reg_user.html', ret='Ошибка')
        else:
            hash_object = hashlib.md5(pass1.encode())
            role = 'client'
            query = """INSERT INTO users (email, nickname, login, password, role) VALUES (?, ?, ?, ?, ?)"""
            cursor.execute(query, (email, name, login, hash_object.hexdigest(), role))
            db.commit()
            return render_template('reg_user.html', ret='Успех')
    return render_template('reg_user.html')


@app.route('/add_a_service/', methods=['GET', 'POST'])
def add_a_service():
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    if user['role'] != 'manager':
        return redirect('/')
    if request.method == 'POST':
        serv_name = request.form.get("name_of_service", "")
        serv_price = request.form.get("price_of_service", "")
        serv_description = request.form.get("description_of_service", "")
        if serv_name and serv_price:
            db = get_db()
            cursor = db.cursor()
            query = '''INSERT INTO services_list (title, price, description) VALUES (?, ?, ?)'''
            cursor.execute(query, (serv_name, serv_price, serv_description))
            db.commit()
            return render_template('add_a_service.html', itog='1')
    return render_template('add_a_service.html', user=user)


@app.route('/choose_a_service/', methods=['GET', 'POST'])
def choose_a_service():
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    if user['role'] != 'client':
        return redirect('/')
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT id, nickname FROM users WHERE role = "stuff"''')
    masters = cursor.fetchall()
    mlist = get_users(masters)
    cursor.execute('''SELECT id, title, price, description FROM services_list''')
    services = cursor.fetchall()
    slist = get_users(services)
    selected_master = request.form.get('master', '')
    selected_date = request.form.get('appointment_date', '')
    selected_service = request.form.get('service', '')
    service_description = ""
    if selected_service:
        cursor.execute('''SELECT description FROM services_list WHERE id = ?''', (selected_service,))
        result = cursor.fetchone()
        if result:
            service_description = result[0]
    booked_times = []
    if selected_master and selected_date:
        cursor.execute('''SELECT appointment_time FROM appoinments 
                         WHERE master_id = ? AND appointment_date = ?''',
                       (selected_master, selected_date))
        booked_times = [time[0] for time in cursor.fetchall()]
    all_time_slots = []
    for hour in range(9, 18):
        all_time_slots.append(f"{hour:02d}:00")
        all_time_slots.append(f"{hour:02d}:30")
    available_time_slots = [time for time in all_time_slots if time not in booked_times]
    all_data = [mlist, slist, available_time_slots, booked_times, service_description]
    return render_template('choose_a_service.html', all=all_data, q='0', user=user)


@app.route('/appointment/', methods=['POST'])
def appointment():
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    if user['role'] != 'client':
        return redirect('/')
    master_id = request.form.get('master')
    service_id = request.form.get('service')
    appointment_time = request.form.get('appointment_time')
    appointment_date = request.form.get('appointment_date')
    model_and_mark = request.form.get('model_and_mark')
    client_id = user['id']
    db = get_db()
    cursor = db.cursor()
    query = '''INSERT INTO appoinments (client_id, master_id, service_id, appointment_date, appointment_time, model_and_mark) VALUES (?, ?, ?, ?, ?, ?)'''
    cursor.execute(query, (client_id, master_id, service_id, appointment_date, appointment_time, model_and_mark))
    db.commit()
    return redirect('/choose_a_service/?q=1')


@app.route('/service_list/')
def service_list():
    if 'user' in session:
        user = session.get('user')
    else:
        user = ''
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT id, title, price, description FROM services_list''')
    services = cursor.fetchall()
    slist = get_users(services)
    return render_template('service_list.html', slist=slist, user=user)


@app.route('/delete_service/<int:service_id>', methods=['POST'])
def delete_service(service_id):
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    if user['role'] != 'manager':
        return redirect('/')
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT COUNT(*) FROM appoinments WHERE service_id = ?''', (service_id,))
    appointment_count = cursor.fetchone()[0]
    if appointment_count > 0:
        return redirect('/service_list/?error=has_appointments')
    else:
        cursor.execute('''DELETE FROM services_list WHERE id = ?''', (service_id,))
        db.commit()
        return redirect('/service_list/?success=deleted')


@app.route('/masters_list/')
def masters_list():
    if 'user' in session:
        user = session.get('user')
    else:
        user = ''
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT nickname, email FROM users WHERE role = "stuff"''')
    masters = cursor.fetchall()
    mlist = get_users(masters)
    return render_template('masters_list.html', mlist=mlist, user=user)


@app.route('/add_a_master/', methods=['GET', 'POST'])
def add_a_master():
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    if user['role'] != 'manager':
        return redirect('/')
    if request.method == 'POST':
        m_email = request.form.get("email_of_m", "")
        m_nickname = request.form.get("nickname_of_m", "")
        m_login = request.form.get("login_of_m", "")
        m_pass = request.form.get("pass_of_m", "")
        if all([m_email, m_nickname, m_login, m_pass]):
            db = get_db()
            cursor = db.cursor()
            cursor.execute("SELECT id FROM users WHERE email = ? OR login = ?", (m_email, m_login))
            existing_user = cursor.fetchone()
            if existing_user:
                return render_template('add_a_master.html', itog='0')
            query = '''INSERT INTO users (email, nickname, login, password, role) VALUES (?, ?, ?, ?, ?)'''
            cursor.execute(query, (m_email, m_nickname, m_login, m_pass, "stuff"))
            db.commit()
            return render_template('add_a_master.html', itog='1')
    return render_template('add_a_master.html', user=user)


@app.route('/my_services/')
def my_services():
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    user_id = user['id']
    db = get_db()
    cursor = db.cursor()
    if user['role'] == 'client':
        query = '''SELECT 
                   s.title as service_title, 
                   u.nickname as master_name, 
                   s.price,
                   a.id as appointment_id,
                   a.appointment_date,
                   a.appointment_time,
                   a.model_and_mark
                   FROM appoinments a
                   JOIN services_list s ON a.service_id = s.id
                   JOIN users u ON a.master_id = u.id
                   WHERE a.client_id = ?'''
    elif user['role'] == 'stuff':
        query = '''SELECT 
                   s.title as service_title, 
                   u.nickname as client_name, 
                   s.price,
                   a.id as appointment_id,
                   a.appointment_date,
                   a.appointment_time
                   FROM appoinments a
                   JOIN services_list s ON a.service_id = s.id
                   JOIN users u ON a.client_id = u.id
                   WHERE a.master_id = ?'''
    else:
        return render_template('my_services.html', services=[])
    cursor.execute(query, (user_id,))
    appointments = cursor.fetchall()
    services = []
    for appointment in appointments:
        services.append({
            'service_title': appointment[0],
            'master_name': appointment[1] if user['role'] == 'client' else 'Клиент: ' + appointment[1],
            'price': appointment[2],
            'appointment_id': appointment[3],
            'appointment_date': appointment[4],
            'appointment_time': appointment[5],
            'model_and_mark': appointment[6]
        })
    return render_template('my_services.html', services=services, user=user)


@app.route('/manager_services/')
def manager_services():
    if 'user' not in session:
        return redirect('/login_user/')
    user = session.get('user')
    if user['role'] != 'manager':
        return redirect('/')
    db = get_db()
    cursor = db.cursor()
    query = '''SELECT 
               a.id as appointment_id,
               u_client.nickname as client_name,
               u_master.nickname as master_name,
               s.title as service_title,
               s.price,
               a.appointment_date,
               a.appointment_time
               FROM appoinments a
               JOIN services_list s ON a.service_id = s.id
               JOIN users u_client ON a.client_id = u_client.id
               JOIN users u_master ON a.master_id = u_master.id
               ORDER BY a.appointment_date, a.appointment_time'''

    cursor.execute(query)
    all_appointments = cursor.fetchall()

    appointments = []
    for appointment in all_appointments:
        appointments.append({
            'appointment_id': appointment[0],
            'client_name': appointment[1],
            'master_name': appointment[2],
            'service_title': appointment[3],
            'price': appointment[4],
            'appointment_date': appointment[5],
            'appointment_time': appointment[6]
        })

    return render_template('manager_services.html', appointments=appointments, user=user)


@app.route('/exit/')
def exit():
    session.clear()
    return redirect('/')


@app.route('/profile/')
def profile():
    if 'user' not in session:
        return redirect('/login_user/')
    return render_template('profile.html', user=session.get('user'))

@app.route('/delete_appointment/<int:appointment_id>/', methods=['POST'])
def delete_appointment(appointment_id):
    if 'user' not in session:
        return redirect('/login_user/')
    else:
        db = get_db()
        cursor = db.cursor()
        query = '''DELETE FROM appoinments WHERE id = ?'''
        cursor.execute(query, (appointment_id,))
        db.commit()
        q = 1
        user = session.get('user')
        return render_template('my_services.html', q = q, user = user)



if __name__ == '__main__':
    app.run(debug=True)