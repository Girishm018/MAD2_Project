from flask import Flask
from flask_security import Security
from flask_security.utils import hash_password
from flask_restful import Api, Resource
from flask_cors import CORS

from controllers.database import db, cache
from controllers.config import Config
from controllers.user_datastore import user_datastore

from celery_app import celery


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    cache.init_app(app)

    # Keep Celery config in new-style keys only (Celery 5.x)
    from celery_app import celery
    celery.conf.update(
        broker_url=app.config.get("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0"),
        result_backend=app.config.get("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/0"),
        timezone=app.config.get("CELERY_TIMEZONE", "Asia/Kolkata"),
        enable_utc=app.config.get("CELERY_ENABLE_UTC", False),
    )

    security = Security(app, user_datastore)
    api = Api(app, prefix="/api")

    with app.app_context():
        db.create_all()

        # Create roles if not exist
        admin_role = user_datastore.find_or_create_role(
            name="admin", description="Administrator"
        )
        patient_role = user_datastore.find_or_create_role(
            name="patient", description="Patient"
        )

        # Create default admin
        if not user_datastore.find_user(email="admin@gmail.com"):
            user_datastore.create_user(
                email="admin@gmail.com",
                password=hash_password("admin123"),
                full_name="Admin User",
                phone="1234567890",
                roles=[admin_role],
            )

        db.session.commit()

    return app, api


app, api = create_app()
CORS(app)


# ==========================
# BASIC INDEX
# ==========================
class Index(Resource):
    def get(self):
        return {
            "message": "Welcome to the Hospital Management System API"
        }


api.add_resource(Index, "/")


# ==========================
# AUTH APIs
# ==========================
from controllers.authentication_apis import (
    LoginAPI,
    LogoutAPI,
    RegisterAPI,
)

api.add_resource(RegisterAPI, "/register")
api.add_resource(LoginAPI, "/login")
api.add_resource(LogoutAPI, "/logout")


# ==========================
# CRUD APIs
# ==========================
from controllers.crud_apis import (
    CreateDepartmentAPI,
    CreateDoctorAPI,
    ListDoctorsAPI,
    BookAppointmentAPI,
    CancelAppointmentAPI,
    AddTreatmentAPI,
    ViewAppointmentsAPI,
    ProvideAvailabilityAPI,
    GetDoctorAvailabilityAPI,
    ListDepartmentsAPI,
    AdminStatsAPI,
    ExportCSVAPI,
    ExportCSVStatusAPI,
    DownloadCSVAPI,          # ← ADD THIS
    RescheduleAppointmentAPI, # ← ADD THIS if not already there
    SearchPatientsAPI,
    AdminUpdateAppointmentStatusAPI,
    AdminSearchDoctorsAPI,
    AdminUpdateDoctorAPI,
    AdminBlacklistPatientAPI,
    EditPatientProfileAPI,
)

api.add_resource(CreateDepartmentAPI, "/admin/department")
api.add_resource(CreateDoctorAPI, "/admin/doctor")
api.add_resource(ListDoctorsAPI, "/doctors")

api.add_resource(BookAppointmentAPI, "/patient/book")
api.add_resource(CancelAppointmentAPI, "/patient/cancel/<int:appointment_id>")

api.add_resource(AddTreatmentAPI, "/doctor/treatment/<int:appointment_id>")
api.add_resource(ViewAppointmentsAPI, "/appointments")

api.add_resource(ProvideAvailabilityAPI, "/doctor/availability")
api.add_resource(GetDoctorAvailabilityAPI, "/doctor/<int:doctor_id>/availability")

api.add_resource(ListDepartmentsAPI, "/admin/departments")
api.add_resource(AdminStatsAPI, "/admin/stats")

api.add_resource(EditPatientProfileAPI,   "/patient/profile")

# Then register the routes:
api.add_resource(ExportCSVAPI, "/patient/export")
api.add_resource(ExportCSVStatusAPI, "/patient/export/status/<string:task_id>")
api.add_resource(DownloadCSVAPI, "/patient/export/download")  # ← ADD THIS
api.add_resource(RescheduleAppointmentAPI, "/patient/reschedule/<int:appointment_id>")  # ← ADD THIS
api.add_resource(SearchPatientsAPI, "/admin/patients/search")  # ← ADD THIS
api.add_resource(AdminUpdateAppointmentStatusAPI, "/admin/appointments/<int:appointment_id>/status")
api.add_resource(AdminSearchDoctorsAPI, "/admin/doctors/search")
api.add_resource(AdminUpdateDoctorAPI, "/admin/doctor/<int:doctor_id>")
api.add_resource(AdminBlacklistPatientAPI, "/admin/patient/<int:patient_id>/blacklist")



if __name__ == "__main__":
    app.run(debug=True)
