from flask_restful import Resource
from flask import request, jsonify, make_response, current_app, send_file
from flask_security import auth_token_required, roles_required, current_user
from controllers.database import db
from controllers.database import cache
from controllers.models import * 
from controllers.tasks import export_patient_csv
from celery.result import AsyncResult
from celery_app import celery
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
import os


# =====================================================
# ADMIN: CREATE DEPARTMENT
# =====================================================
class CreateDepartmentAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def post(self):
        data = request.get_json()

        name = data.get("name")
        description = data.get("description")

        if not name:
            return make_response(jsonify({"message": "Department name required"}), 400)

        if Department.query.filter_by(name=name).first():
            return make_response(jsonify({"message": "Department already exists"}), 400)

        dept = Department(name=name, description=description)
        db.session.add(dept)
        db.session.commit()
        cache.clear()

        return make_response(jsonify({"message": "Department created"}), 201)


# =====================================================
# ADMIN: CREATE DOCTOR
# =====================================================
import uuid
from flask_security.utils import hash_password
from controllers.user_datastore import user_datastore

class CreateDoctorAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def post(self):
        data = request.get_json()

        email = data.get("email")
        password = data.get("password")
        full_name = data.get("full_name")
        phone = data.get("phone")
        specialization = data.get("specialization")
        department_id = data.get("department_id")

        if not email or not password:
            return make_response(jsonify({"message": "Email & Password required"}), 400)

        if User.query.filter_by(email=email).first():
            return make_response(jsonify({"message": "Doctor already exists"}), 400)

        doctor_role = user_datastore.find_role("doctor")
        if not doctor_role:
            doctor_role = user_datastore.create_role(
                name="doctor",
                description="Doctor Role"
            )

        doctor = user_datastore.create_user(
            email=email,
            password=hash_password(password),
            full_name=full_name,
            phone=phone,
            specialization=specialization,
            fs_uniquifier=str(uuid.uuid4()),
            roles=[doctor_role],
        )

        db.session.commit()

        profile = DoctorProfile(
            user_id=doctor.id,
            department_id=department_id,
            experience_years=0,
            bio="",
        )

        db.session.add(profile)
        db.session.commit()
        cache.clear()

        return make_response(jsonify({"message": "Doctor created"}), 201)

# =====================================================
# LIST ALL DOCTORS
# =====================================================
# =====================================================
# LIST / SEARCH DOCTORS
# =====================================================
class ListDoctorsAPI(Resource):

    @auth_token_required
    @cache.cached(timeout=60, query_string=True)
    def get(self):

        name = request.args.get("name")
        specialization = request.args.get("specialization")

        query = DoctorProfile.query.join(User).join(Department)

        if name:
            query = query.filter(User.full_name.ilike(f"%{name}%"))

        if specialization:
            query = query.filter(
                or_(
                    Department.name.ilike(f"%{specialization}%"),
                    User.specialization.ilike(f"%{specialization}%")
                )
            )

        doctors = query.all()

        result = []
        for profile in doctors:
            result.append({
                "id": profile.user.id,
                "full_name": profile.user.full_name,
                "email": profile.user.email,
                "phone": profile.user.phone,
                "department": profile.department.name if profile.department else None,
                "specialization": profile.user.specialization
            })

        return make_response(jsonify(result), 200)
# =====================================================
# PATIENT: BOOK APPOINTMENT
# =====================================================
from datetime import datetime

class BookAppointmentAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def post(self):
        data = request.get_json()

        doctor_id = data.get("doctor_id")
        appointment_date_str = data.get("appointment_date")
        appointment_time = data.get("appointment_time")

        if not doctor_id or not appointment_date_str or not appointment_time:
            return make_response(jsonify({
                "message": "All fields are required"
            }), 400)

        try:
            appointment_date = datetime.strptime(
                appointment_date_str, "%Y-%m-%d"
            ).date()
        except ValueError:
            return make_response(jsonify({
                "message": "Date format must be YYYY-MM-DD"
            }), 400)
        
        if appointment_date < datetime.today().date():
            return make_response(jsonify({
                "message": "Cannot book appointment in the past"
            }), 400)

        # Check doctor availability
        availability = DoctorAvailability.query.filter_by(
            doctor_id=doctor_id,
            available_date=appointment_date,
            start_time=appointment_time
        ).first()

        if not availability:
            return make_response(jsonify({
                "message": "Doctor not available at selected time"
            }), 400)

        # Prevent active double booking for the slot
        existing_active = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == appointment_date,
            Appointment.appointment_time == appointment_time,
            Appointment.status == "Booked"
        ).first()

        if existing_active:
            return make_response(jsonify({
                "message": "Slot already booked"
            }), 400)

        # If a cancelled record exists for this slot, reuse it and mark as booked again.
        cancelled_slot = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status="Cancelled"
        ).first()

        if cancelled_slot:
            updated = (
                Appointment.query
                .filter_by(id=cancelled_slot.id, status="Cancelled")
                .update(
                    {
                        "patient_id": current_user.id,
                        "status": "Booked",
                        "created_at": datetime.utcnow(),
                    },
                    synchronize_session=False,
                )
            )

            if updated == 0:
                db.session.rollback()
                return make_response(jsonify({
                    "message": "Slot already booked"
                }), 400)

            db.session.commit()
            cache.clear()

            return make_response(jsonify({
                "message": "Appointment booked"
            }), 201)

        appointment = Appointment(
            patient_id=current_user.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
        )

        db.session.add(appointment)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return make_response(jsonify({
                "message": "Slot already booked"
            }), 400)

        cache.clear()

        return make_response(jsonify({
            "message": "Appointment booked"
        }), 201)
# =====================================================
# PATIENT: CANCEL APPOINTMENT
# =====================================================
class CancelAppointmentAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def put(self, appointment_id):

        appointment = Appointment.query.get(appointment_id)

        if not appointment:
            return make_response(jsonify({"message": "Appointment not found"}), 404)

        if appointment.patient_id != current_user.id:
            return make_response(jsonify({"message": "Unauthorized"}), 403)

        if appointment.status == "Completed":
            return make_response(jsonify({
                "message": "Completed appointments cannot be cancelled"
            }), 400)

        if appointment.status == "Cancelled":
            return make_response(jsonify({
                "message": "Appointment already cancelled"
            }), 400)

        appointment.status = "Cancelled"
        db.session.commit()
        cache.clear()

        return make_response(jsonify({"message": "Appointment cancelled"}), 200)

# =====================================================
# DOCTOR: ADD TREATMENT
# =====================================================
class AddTreatmentAPI(Resource):

    @auth_token_required
    @roles_required("doctor")
    def post(self, appointment_id):

        appointment = Appointment.query.get(appointment_id)

        if not appointment:
            return make_response(jsonify({"message": "Appointment not found"}), 404)

        if appointment.doctor_id != current_user.id:
            return make_response(jsonify({"message": "Unauthorized"}), 403)

        
        # ✅ PREVENT DUPLICATE TREATMENT
        if appointment.treatment:
            return make_response(jsonify({
                "message": "Treatment already added for this appointment"
            }), 400)

        data = request.get_json()

        diagnosis = data.get("diagnosis")
        prescription = data.get("prescription")
        notes = data.get("notes")

        treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=diagnosis,
            prescription=prescription,
            notes=notes
        )

        appointment.status = "Completed"

        db.session.add(treatment)
        db.session.commit()
        cache.clear()

        return make_response(jsonify({"message": "Treatment added"}), 201)


# =====================================================
# VIEW APPOINTMENTS (Role Based)
# =====================================================
class ViewAppointmentsAPI(Resource):

    @auth_token_required
    def get(self):

        if current_user.has_role("admin"):
            appointments = Appointment.query.all()

        elif current_user.has_role("doctor"):
            appointments = Appointment.query.filter_by(
                doctor_id=current_user.id
            ).all()

        else:
            appointments = Appointment.query.filter_by(
                patient_id=current_user.id
            ).all()

        result = []

        for appt in appointments:
            result.append({
           "id": appt.id,
           "patient_name": appt.patient.full_name,
           "doctor_name": appt.doctor.full_name,
           "date": str(appt.appointment_date),
           "time": appt.appointment_time,
           "status": appt.status,
           "diagnosis": appt.treatment.diagnosis if appt.treatment else None,
           "prescription": appt.treatment.prescription if appt.treatment else None,
           "notes": appt.treatment.notes if appt.treatment else None
     })

        return make_response(jsonify(result), 200)



# =====================================================
# LIST ALL DEPARTMENTS
# =====================================================
class ListDepartmentsAPI(Resource):

    @auth_token_required
    @cache.cached(timeout=60)
    def get(self):
        departments = Department.query.all()

        result = []
        for d in departments:
            result.append({
                "id": d.id,
                "name": d.name,
                "description": d.description
            })

        return make_response(jsonify(result), 200)


# =====================================================
# ADMIN DASHBOARD STATS
# =====================================================
class AdminStatsAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    @cache.cached(timeout=30)
    def get(self):

        from controllers.models import Role

        total_doctors = (
            User.query
            .join(User.roles)
            .filter(Role.name == "doctor")
            .count()
        )

        total_patients = (
            User.query
            .join(User.roles)
            .filter(Role.name == "patient")
            .count()
        )

        total_appointments = Appointment.query.count()

        return make_response(jsonify({
            "total_doctors": total_doctors,
            "total_patients": total_patients,
            "total_appointments": total_appointments
        }), 200)
    

    
class ProvideAvailabilityAPI(Resource):

    @auth_token_required
    @roles_required("doctor")
    def post(self):

        data = request.get_json()

        available_date_str = data.get("available_date")
        start_time = data.get("start_time")
        end_time = data.get("end_time")

        if not available_date_str or not start_time:
            return make_response(jsonify({
                "message": "Date and start time required"
            }), 400)

        try:
            available_date = datetime.strptime(
                available_date_str, "%Y-%m-%d"
            ).date()
        except ValueError:
            return make_response(jsonify({
                "message": "Invalid date format"
            }), 400)

        existing = DoctorAvailability.query.filter_by(
            doctor_id=current_user.id,
            available_date=available_date,
            start_time=start_time
        ).first()

        if existing:
            return make_response(jsonify({
                "message": "Slot already exists"
            }), 400)

        availability = DoctorAvailability(
            doctor_id=current_user.id,
            available_date=available_date,
            start_time=start_time,
            end_time=end_time
        )

        db.session.add(availability)
        db.session.commit()

        return make_response(jsonify({
            "message": "Availability added"
        }), 201) 
    

from datetime import datetime

class GetDoctorAvailabilityAPI(Resource):

    @auth_token_required
    def get(self, doctor_id):

        today = datetime.today().date()

        availabilities = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor_id,
            DoctorAvailability.available_date >= today
        ).order_by(
            DoctorAvailability.available_date.asc(),
            DoctorAvailability.start_time.asc()
        ).all()

        booked_appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date >= today,
            Appointment.status == "Booked"
        ).all()

        booked_slots = {
            (str(a.appointment_date), a.appointment_time): a
            for a in booked_appointments
        }

        result = []

        for slot in availabilities:
            key = (str(slot.available_date), slot.start_time)
            booked = booked_slots.get(key)

            result.append({
                "date": str(slot.available_date),
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "occupied": bool(booked),
                "occupied_by_me": bool(booked and booked.patient_id == current_user.id)
            })

        return make_response(jsonify(result), 200)
    


class ExportCSVAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def post(self):

        task = export_patient_csv.delay(current_user.id)

        return make_response(jsonify({
            "message": "CSV export started",
            "task_id": task.id
        }), 202)


class ExportCSVStatusAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def get(self, task_id):

        task = AsyncResult(task_id, app=celery)

        response = {
            "task_id": task_id,
            "state": task.state
        }

        if task.state == "SUCCESS":
            result = task.result or {}
            response["result"] = result

        elif task.state == "FAILURE":
            response["error"] = str(task.result)

        return make_response(jsonify(response), 200)


class DownloadCSVAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def get(self):

        file_path = os.path.join(
            current_app.root_path,
            "exports",
            f"patient_{current_user.id}_report.csv"
        )

        if not os.path.exists(file_path):
            return make_response(jsonify({
                "message": "File not ready. Please trigger export first via POST /api/patient/export"
            }), 404)

        return send_file(
            file_path,
            mimetype="text/csv",
            as_attachment=True,
            download_name=f"patient_{current_user.id}_report.csv"
        )

class RescheduleAppointmentAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def put(self, appointment_id):

        data = request.get_json()

        new_date = data.get("appointment_date")
        new_time = data.get("appointment_time")

        appointment = Appointment.query.get(appointment_id)

        if not appointment:
            return {"message": "Appointment not found"}, 404

        if appointment.patient_id != current_user.id:
            return {"message": "Unauthorized"}, 403

        appointment.appointment_date = new_date
        appointment.appointment_time = new_time

        db.session.commit()

        return {"message": "Appointment rescheduled"}


class AdminUpdateAppointmentStatusAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, appointment_id):
        data = request.get_json() or {}
        new_status = data.get("status")

        if new_status not in {"Booked", "Completed", "Cancelled"}:
            return make_response(jsonify({
                "message": "Status must be Booked, Completed, or Cancelled"
            }), 400)

        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return make_response(jsonify({"message": "Appointment not found"}), 404)

        if appointment.status == "Completed" and new_status == "Booked":
            return make_response(jsonify({
                "message": "Completed appointment cannot be moved back to Booked"
            }), 400)

        appointment.status = new_status
        db.session.commit()
        cache.clear()

        return make_response(jsonify({"message": "Appointment status updated"}), 200)


class AdminSearchDoctorsAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):
        name = request.args.get("name")
        specialization = request.args.get("specialization")

        query = DoctorProfile.query.join(User).join(Department, isouter=True)

        if name:
            query = query.filter(User.full_name.ilike(f"%{name}%"))

        if specialization:
            query = query.filter(
                or_(
                    User.specialization.ilike(f"%{specialization}%"),
                    Department.name.ilike(f"%{specialization}%")
                )
            )

        doctors = query.all()
        result = []
        for profile in doctors:
            result.append({
                "id": profile.user.id,
                "full_name": profile.user.full_name,
                "email": profile.user.email,
                "phone": profile.user.phone,
                "specialization": profile.user.specialization,
                "department": profile.department.name if profile.department else None,
                "blacklisted": profile.user.blacklisted,
                "experience_years": profile.experience_years,
                "bio": profile.bio,
            })

        return make_response(jsonify(result), 200)


class AdminUpdateDoctorAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, doctor_id):
        data = request.get_json() or {}

        doctor = User.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({"message": "Doctor not found"}), 404)
        if not doctor.has_role("doctor"):
            return make_response(jsonify({"message": "User is not a doctor"}), 400)

        doctor.full_name = data.get("full_name", doctor.full_name)
        doctor.phone = data.get("phone", doctor.phone)
        doctor.specialization = data.get("specialization", doctor.specialization)

        if "blacklisted" in data:
            doctor.blacklisted = bool(data.get("blacklisted"))

        profile = DoctorProfile.query.filter_by(user_id=doctor.id).first()
        if profile:
            profile.department_id = data.get("department_id", profile.department_id)
            profile.experience_years = data.get("experience_years", profile.experience_years)
            profile.bio = data.get("bio", profile.bio)

        db.session.commit()
        cache.clear()
        return make_response(jsonify({"message": "Doctor updated"}), 200)


class AdminBlacklistPatientAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, patient_id):
        data = request.get_json() or {}
        patient = User.query.get(patient_id)

        if not patient:
            return make_response(jsonify({"message": "Patient not found"}), 404)
        if not patient.has_role("patient"):
            return make_response(jsonify({"message": "User is not a patient"}), 400)

        patient.blacklisted = bool(data.get("blacklisted", True))
        db.session.commit()
        cache.clear()

        return make_response(jsonify({
            "message": "Patient blacklist updated",
            "blacklisted": patient.blacklisted
        }), 200)


class SearchPatientsAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        name = request.args.get("name")
        patient_id = request.args.get("id")
        phone = request.args.get("phone")
        email = request.args.get("email")

        query = User.query.join(User.roles).filter(Role.name == "patient")

        if name:
            query = query.filter(User.full_name.ilike(f"%{name}%"))
        if patient_id:
            query = query.filter(User.id == patient_id)
        if phone:
            query = query.filter(User.phone.ilike(f"%{phone}%"))
        if email:
            query = query.filter(User.email.ilike(f"%{email}%"))

        patients = query.all()

        result = []

        for p in patients:
            result.append({
                "id": p.id,
                "name": p.full_name,
                "email": p.email,
                "phone": p.phone,
                "blacklisted": p.blacklisted
            })

        return make_response(jsonify(result), 200)


class EditPatientProfileAPI(Resource):

    @auth_token_required
    @roles_required("patient")
    def get(self):
        return make_response(jsonify({
            "id":        current_user.id,
            "full_name": current_user.full_name,
            "email":     current_user.email,
            "phone":     current_user.phone,
        }), 200)

    @auth_token_required
    @roles_required("patient")
    def put(self):
        data = request.get_json() or {}

        full_name    = data.get("full_name", "").strip()
        phone        = data.get("phone", "").strip()
        new_password = data.get("new_password", "").strip()

        if not full_name:
            return make_response(jsonify({"message": "Full name is required"}), 400)
        if phone and len(phone) < 7:
            return make_response(jsonify({"message": "Enter a valid phone number"}), 400)
        if new_password and len(new_password) < 6:
            return make_response(jsonify({"message": "Password must be at least 6 characters"}), 400)

        current_user.full_name = full_name
        current_user.phone     = phone

        if new_password:
            from flask_security.utils import hash_password
            current_user.password = hash_password(new_password)

        db.session.commit()
        cache.clear()
        return make_response(jsonify({"message": "Profile updated successfully"}), 200) 


# =====================================================
# PAYMENT API
# =====================================================
