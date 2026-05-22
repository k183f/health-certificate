from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'health-certificate-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class HealthRecord(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100))
    gender = db.Column(db.String(10))
    age = db.Column(db.String(10))
    id_number = db.Column(db.String(50))
    category = db.Column(db.String(50))
    number = db.Column(db.String(50))
    hospital1 = db.Column(db.String(200))
    hospital2 = db.Column(db.String(200))
    hospital3 = db.Column(db.String(200))
    expiration_date = db.Column(db.String(50))
    photo_data = db.Column(db.Text)
    photo_format = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'gender': self.gender, 'age': self.age,
            'id_number': self.id_number, 'category': self.category, 'number': self.number,
            'hospital1': self.hospital1, 'hospital2': self.hospital2, 'hospital3': self.hospital3,
            'expiration_date': self.expiration_date, 'photo_data': self.photo_data,
            'photo_format': self.photo_format,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }

@app.route('/')
def index():
    if 'admin_logged_in' not in session:
        return redirect(url_for('login'))
    records = HealthRecord.query.order_by(HealthRecord.created_at.desc()).all()
    return render_template('index.html', records=records)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == 'admin123':
            session['admin_logged_in'] = True
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='密码错误')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('login'))

@app.route('/api/records', methods=['POST'])
def add_record():
    data = request.get_json()
    photo_data = data.get('photo', {}).get('data') if data.get('photo') else None
    photo_format = data.get('photo', {}).get('format') if data.get('photo') else None
    record = HealthRecord(
        name=data.get('name'), gender=data.get('gender'), age=data.get('age'),
        id_number=data.get('id_number'), category=data.get('category'),
        number=data.get('number'), hospital1=data.get('hospital1'),
        hospital2=data.get('hospital2'), hospital3=data.get('hospital3'),
        expiration_date=data.get('expiration_date'),
        photo_data=photo_data, photo_format=photo_format
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({'success': True, 'message': '记录保存成功', 'id': record.id}), 201

@app.route('/api/records', methods=['GET'])
def get_records():
    records = HealthRecord.query.order_by(HealthRecord.created_at.desc()).all()
    return jsonify([record.to_dict() for record in records])

@app.route('/api/records/<record_id>', methods=['GET'])
def get_record(record_id):
    record = HealthRecord.query.get(record_id)
    if record:
        return jsonify(record.to_dict())
    return jsonify({'error': '记录不存在'}), 404

@app.route('/api/records/<record_id>', methods=['DELETE'])
def delete_record(record_id):
    if 'admin_logged_in' not in session:
        return jsonify({'error': '未授权'}), 401
    record = HealthRecord.query.get(record_id)
    if record:
        db.session.delete(record)
        db.session.commit()
        return jsonify({'success': True, 'message': '记录已删除'})
    return jsonify({'error': '记录不存在'}), 404

@app.route('/record/<record_id>')
def view_record(record_id):
    if 'admin_logged_in' not in session:
        return redirect(url_for('login'))
    record = HealthRecord.query.get(record_id)
    if record:
        return render_template('view_record.html', record=record)
    return '记录不存在'

@app.route('/delete/<record_id>')
def delete_record_page(record_id):
    if 'admin_logged_in' not in session:
        return redirect(url_for('login'))
    record = HealthRecord.query.get(record_id)
    if record:
        db.session.delete(record)
        db.session.commit()
    return redirect(url_for('index'))

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)