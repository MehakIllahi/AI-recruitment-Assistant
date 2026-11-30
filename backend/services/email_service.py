import smtplib

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

from config.email_config import *


# ==========================================
# Generic Email Sender
# ==========================================

def send_email(receiver, subject, body, attachment=None, attachment_filename=None):
    """
    attachment: optional raw bytes (e.g. a PDF) to attach to the email.
    attachment_filename: filename shown to the recipient for that attachment.
    """

    try:

        msg = MIMEMultipart()

        msg["From"] = EMAIL_ADDRESS
        msg["To"] = receiver
        msg["Subject"] = subject

        msg.attach(
            MIMEText(body, "plain")
        )

        if attachment:
            part = MIMEApplication(attachment, Name=attachment_filename or "attachment.pdf")
            part["Content-Disposition"] = f'attachment; filename="{attachment_filename or "attachment.pdf"}"'
            msg.attach(part)

        smtp = smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT
        )

        smtp.starttls()

        smtp.login(
            EMAIL_ADDRESS,
            EMAIL_PASSWORD
        )

        smtp.sendmail(
            EMAIL_ADDRESS,
            receiver,
            msg.as_string()
        )

        smtp.quit()

        return True

    except Exception as e:

        print("EMAIL ERROR")
        print(e)

        return False


# ==========================================
# AI Shortlisted Email
# ==========================================

def send_interview_email(candidate):

    subject = "Congratulations! You Have Been Shortlisted"

    body = f"""
Dear {candidate.name},

Congratulations!

We are pleased to inform you that you have been shortlisted based on our AI recruitment process.

Our HR team will contact you soon regarding the next steps of the recruitment process.

Thank you for your interest in joining our organization.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )


# ==========================================
# Rejection Email
# ==========================================

def send_rejection_email(candidate):

    subject = "Application Status"

    body = f"""
Dear {candidate.name},

Thank you for taking the time to apply.

After carefully reviewing your profile, we regret to inform you that you have not been selected for this opportunity.

We truly appreciate your interest in our organization and encourage you to apply again for future openings that match your skills.

We wish you all the very best for your career.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )


# ==========================================
# Round 1 Completed / Passed
# ==========================================

def send_round1_complete_email(candidate, job_title=""):

    subject = "You Have Cleared Interview Round 1"

    body = f"""
Dear {candidate.name},

Congratulations!

We are pleased to inform you that you have successfully cleared Round 1 of
the interview process{f' for the {job_title} position' if job_title else ''}.

Our team will be in touch shortly to schedule Round 2.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )


# ==========================================
# Round 2 Scheduled
# ==========================================

def send_round2_scheduled_email(candidate, interview):

    subject = "Interview Round 2 Scheduled"

    details = f"""
Date: {interview.interview_date}
Time: {interview.interview_time}
Mode: {interview.interview_mode}
"""

    if interview.meeting_link:
        details += f"Meeting Link: {interview.meeting_link}\n"

    if interview.location:
        details += f"Location: {interview.location}\n"

    body = f"""
Dear {candidate.name},

Great news! Following your success in Round 1, we would like to invite you
to Round 2 of the interview process.

{details}
Please be available a few minutes before the scheduled time.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )


# ==========================================
# Interview Scheduled / Rescheduled (any round)
# ==========================================
#
# Used for both the initial schedule and a reschedule, for any round
# (Round 1, Round 2, ...). Includes the From-To time window and, for
# Google Meet interviews, the meeting link.

def send_interview_scheduled_email(candidate, interview, rescheduled=False):

    action = "Rescheduled" if rescheduled else "Scheduled"

    subject = f"Interview {interview.interview_round} {action}"

    time_str = (
        interview.interview_time.strftime("%H:%M")
        if hasattr(interview.interview_time, "strftime")
        else str(interview.interview_time)
    )

    if interview.interview_end_time:
        end_str = (
            interview.interview_end_time.strftime("%H:%M")
            if hasattr(interview.interview_end_time, "strftime")
            else str(interview.interview_end_time)
        )
        time_str = f"{time_str} - {end_str}"

    details = f"""
Date: {interview.interview_date}
Time: {time_str}
Mode: {interview.interview_mode}
"""

    if interview.meeting_link:
        details += f"Meeting Link: {interview.meeting_link}\n"

    if interview.location:
        details += f"Location: {interview.location}\n"

    if rescheduled:
        intro = (
            f"Your {interview.interview_round} interview has been "
            f"rescheduled. Here are the updated details:"
        )
    elif interview.interview_round == "Round 2":
        intro = (
            "Great news! Following your success in Round 1, we would "
            "like to invite you to Round 2 of the interview process."
        )
    else:
        intro = (
            f"We are pleased to invite you to {interview.interview_round} "
            f"of the interview process."
        )

    body = f"""
Dear {candidate.name},

{intro}

{details}
Please be available a few minutes before the scheduled time.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )


# ==========================================
# Round 2 Completed / Passed
# ==========================================

def send_round2_complete_email(candidate, job_title=""):

    subject = "You Have Cleared Interview Round 2"

    body = f"""
Dear {candidate.name},

Congratulations!

You have successfully cleared Round 2 of the interview process{f' for the {job_title} position' if job_title else ''}.

Our HR team is finalizing your candidacy and will be sending your offer
letter shortly.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )


# ==========================================
# Offer Letter Email
# ==========================================

def send_offer_letter_email(candidate, offer):

    subject = f"Offer Letter - {offer.job_title}" if offer.job_title else "Your Offer Letter"

    body = (
        f"Dear {candidate.name},\n\n"
        f"Congratulations! Please find your offer letter attached as a PDF.\n\n"
        f"Best Regards,\n{offer.hr_name or 'HR Team'}\nTeleperformance Recruitment Department"
    )

    pdf_bytes = None
    try:
        from services.pdf_service import generate_offer_letter_pdf
        pdf_bytes = generate_offer_letter_pdf(offer, candidate)
    except Exception as e:
        print("OFFER LETTER PDF GENERATION ERROR:", e)

    safe_name = "".join(c for c in (candidate.name or "candidate") if c.isalnum() or c in (" ", "_", "-")).strip()
    filename = f"Offer_Letter_{safe_name or 'candidate'}.pdf"

    return send_email(
        candidate.email,
        subject,
        body,
        attachment=pdf_bytes,
        attachment_filename=filename if pdf_bytes else None,
    )


# ==========================================
# HR Review Approved
# ==========================================

def send_hr_approved_email(candidate):

    subject = "Application Approved"

    body = f"""
Dear {candidate.name},

Good News!

After review by our HR team, your application has been approved.

You have been shortlisted for the next stage of the recruitment process.

Our HR team will contact you shortly.

Best Regards,

HR Team
Recruitment Department
"""

    return send_email(
        candidate.email,
        subject,
        body
    )
# ==========================================
# Shortlist Email (Alias)
# ==========================================

# ==========================================
# Backward Compatibility
# ==========================================
