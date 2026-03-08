import csv
import os
import smtplib
from datetime import date
from email.message import EmailMessage
from celery_app import celery, flask_app
from controllers.database import db


EXPORT_FOLDER = os.path.join(flask_app.root_path, "exports")


def _send_email(to_email, subject, text_body, html_body=None):
    """
    Send email through configured SMTP server (MailHog by default).
    Returns (True, None) on success, (False, error_message) on failure.
    """
    if not to_email:
        return False, "missing recipient email"

    mail_server = flask_app.config.get("MAIL_SERVER", "127.0.0.1")
    mail_port = int(flask_app.config.get("MAIL_PORT", 1025))
    mail_use_tls = bool(flask_app.config.get("MAIL_USE_TLS", False))
    mail_username = flask_app.config.get("MAIL_USERNAME") or None
    mail_password = flask_app.config.get("MAIL_PASSWORD") or None
    sender = flask_app.config.get("MAIL_DEFAULT_SENDER", "hms-noreply@localhost")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = to_email
    message.set_content(text_body)
    if html_body:
        message.add_alternative(html_body, subtype="html")

    try:
        with smtplib.SMTP(mail_server, mail_port, timeout=15) as smtp:
            if mail_use_tls:
                smtp.starttls()
            if mail_username and mail_password:
                smtp.login(mail_username, mail_password)
            smtp.send_message(message)
        return True, None
    except Exception as exc:
        return False, str(exc)


# =========================
# EXPORT CSV TASK
# =========================
@celery.task
def export_patient_csv(patient_id):

    from controllers.models import Appointment

    if not os.path.exists(EXPORT_FOLDER):
        os.makedirs(EXPORT_FOLDER, exist_ok=True)

    file_path = os.path.join(EXPORT_FOLDER, f"patient_{patient_id}_report.csv")

    appointments = Appointment.query.filter_by(
        patient_id=patient_id,
        status="Completed"
    ).all()

    rows_written = 0
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Patient ID", "Doctor", "Date",
            "Diagnosis", "Prescription", "Notes"
        ])
        for appt in appointments:
            if appt.treatment:
                writer.writerow([
                    appt.patient_id,
                    appt.doctor.full_name,
                    appt.appointment_date,
                    appt.treatment.diagnosis,
                    appt.treatment.prescription,
                    appt.treatment.notes
                ])
                rows_written += 1

    return {
        "file_path": file_path,
        "rows_written": rows_written,
    }


# =========================
# DAILY REMINDER
# =========================
@celery.task
def send_daily_reminders():

    from controllers.models import Appointment

    today = date.today()
    appointments = Appointment.query.filter_by(
        appointment_date=today,
        status="Booked"
    ).all()

    sent_count = 0
    failed = []

    for appt in appointments:
        subject = f"Hospital Visit Reminder - {today}"
        text_body = (
            f"Hello {appt.patient.full_name or 'Patient'},\n\n"
            f"This is a reminder for your appointment today.\n"
            f"Doctor: {appt.doctor.full_name}\n"
            f"Date: {appt.appointment_date}\n"
            f"Time: {appt.appointment_time}\n\n"
            "Please arrive on time.\n"
            "Hospital Management System"
        )
        html_body = f"""
        <html>
          <body>
            <p>Hello {appt.patient.full_name or 'Patient'},</p>
            <p>This is a reminder for your appointment today.</p>
            <ul>
              <li><strong>Doctor:</strong> {appt.doctor.full_name}</li>
              <li><strong>Date:</strong> {appt.appointment_date}</li>
              <li><strong>Time:</strong> {appt.appointment_time}</li>
            </ul>
            <p>Please arrive on time.</p>
            <p>Hospital Management System</p>
          </body>
        </html>
        """
        ok, error = _send_email(appt.patient.email, subject, text_body, html_body)
        if ok:
            sent_count += 1
        else:
            failed.append(
                {
                    "patient_id": appt.patient_id,
                    "email": appt.patient.email,
                    "error": error,
                }
            )

    return {
        "date": str(today),
        "total_scheduled": len(appointments),
        "reminders_sent": sent_count,
        "failed": failed,
    }


# =========================
# MONTHLY REPORT
# =========================
@celery.task
def generate_monthly_reports():

    from datetime import timedelta
    from controllers.models import User, Role, Appointment, MonthlyReportLog

    today = date.today()
    first_day_this_month = today.replace(day=1)
    last_day_previous_month = first_day_this_month - timedelta(days=1)
    report_month = last_day_previous_month.month
    report_year = last_day_previous_month.year

    report_start = last_day_previous_month.replace(day=1)
    report_end = first_day_this_month

    doctors = User.query.join(User.roles).filter(Role.name == "doctor").all()
    generated = []

    for doctor in doctors:
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.status == "Completed",
            Appointment.appointment_date >= report_start,
            Appointment.appointment_date < report_end,
        ).all()

        rows = []
        for appt in appointments:
            diagnosis = appt.treatment.diagnosis if appt.treatment else "-"
            prescription = appt.treatment.prescription if appt.treatment else "-"
            rows.append(
                f"<tr>"
                f"<td>{appt.id}</td>"
                f"<td>{appt.patient.full_name}</td>"
                f"<td>{appt.appointment_date}</td>"
                f"<td>{appt.appointment_time}</td>"
                f"<td>{diagnosis}</td>"
                f"<td>{prescription}</td>"
                f"</tr>"
            )

        subject = f"Monthly Activity Report - {report_month}/{report_year}"
        text_body = (
            f"Hello Dr. {doctor.full_name},\n\n"
            f"Monthly report for {report_month}/{report_year}\n"
            f"Completed appointments: {len(appointments)}\n\n"
            "Please check dashboard for details.\n"
            "Hospital Management System"
        )
        html_body = f"""
        <html>
          <body>
            <h3>Monthly Activity Report</h3>
            <p><strong>Doctor:</strong> {doctor.full_name}</p>
            <p><strong>Month/Year:</strong> {report_month}/{report_year}</p>
            <p><strong>Completed Appointments:</strong> {len(appointments)}</p>
            <table border="1" cellpadding="6" cellspacing="0" style="border-collapse: collapse;">
              <thead>
                <tr>
                  <th>Appointment ID</th>
                  <th>Patient</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Diagnosis</th>
                  <th>Prescription</th>
                </tr>
              </thead>
              <tbody>
                {''.join(rows) if rows else '<tr><td colspan="6">No completed appointments in this month.</td></tr>'}
              </tbody>
            </table>
          </body>
        </html>
        """

        email_sent, email_error = _send_email(doctor.email, subject, text_body, html_body)

        generated.append(
            {
                "doctor_id": doctor.id,
                "doctor_name": doctor.full_name,
                "completed_appointments": len(appointments),
                "month": report_month,
                "year": report_year,
                "email_sent": email_sent,
                "email_error": email_error,
            }
        )

        db.session.add(
            MonthlyReportLog(
                doctor_id=doctor.id,
                month=str(report_month),
                year=report_year,
            )
        )

    db.session.commit()
    return {"generated_reports": generated}
