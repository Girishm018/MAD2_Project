from datetime import datetime, date
from controllers.database import db
from flask_security import UserMixin, RoleMixin




class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    active = db.Column(db.Boolean(), default=True)
    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    fs_token_uniqifier = db.Column(db.String(255), unique=True, nullable=True)


    full_name = db.Column(db.String(150))
    phone = db.Column(db.String(20))
    specialization = db.Column(db.String(150))  
    blacklisted = db.Column(db.Boolean, default=False)

    roles = db.relationship('Role', secondary='user_roles',
                            backref=db.backref('users', lazy='dynamic'))

    
    appointments_as_patient = db.relationship(
        'Appointment',
        foreign_keys='Appointment.patient_id',
        backref='patient',
        lazy=True
    )

    appointments_as_doctor = db.relationship(
        'Appointment',
        foreign_keys='Appointment.doctor_id',
        backref='doctor',
        lazy=True
    )


class Role(db.Model, RoleMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))


class UserRoles(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'))



class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), unique=True, nullable=False)
    description = db.Column(db.Text)

    doctors = db.relationship('DoctorProfile', backref='department', lazy=True)




class DoctorProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'))

    experience_years = db.Column(db.Integer)
    bio = db.Column(db.Text)

    user = db.relationship('User', backref='doctor_profile', uselist=False)


class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(20), nullable=False)

    status = db.Column(db.String(20), default="Booked")  
    # Booked / Completed / Cancelled

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    treatment = db.relationship('Treatment', backref='appointment', uselist=False)

    
    __table_args__ = (
        db.UniqueConstraint(
            'doctor_id',
            'appointment_date',
            'appointment_time',
            name='unique_doctor_slot'
        ),
    )




class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=False)

    diagnosis = db.Column(db.Text)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)

    next_visit_date = db.Column(db.Date)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)




class DoctorAvailability(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    available_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.String(20))
    end_time = db.Column(db.String(20))

    doctor = db.relationship('User', backref='availability')

    __table_args__ = (
        db.UniqueConstraint(
            'doctor_id',
            'available_date',
            'start_time',
            name='unique_doctor_availability'
        ),
    )




class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'))
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    amount = db.Column(db.Float)
    payment_status = db.Column(db.String(20), default="Pending")  

    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)




class MonthlyReportLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    month = db.Column(db.String(20))
    year = db.Column(db.Integer)

    generated_at = db.Column(db.DateTime, default=datetime.utcnow)