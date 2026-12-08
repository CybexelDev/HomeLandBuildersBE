
import logging
import requests

from django.conf import settings
from django.utils.html import escape
from django.utils import timezone


def format_indian_datetime(datetime_value):

    if not datetime_value:
        return "-"

    indian_datetime = timezone.localtime(
        datetime_value,
        timezone=timezone.get_fixed_timezone(330)
    )

    return indian_datetime.strftime('%d %b %Y, %I:%M %p')

logger = logging.getLogger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


# ==========================================================
# COMMON BREVO EMAIL FUNCTION
# ==========================================================

def send_brevo_email(subject, html_content, reply_to=None):

    api_key = settings.BREVO_API_KEY
    sender_email = settings.BREVO_SENDER_EMAIL
    sender_name = settings.BREVO_SENDER_NAME
    receiver_email = settings.BREVO_RECEIVER_EMAIL

    if not all([
        api_key,
        sender_email,
        receiver_email
    ]):

        logger.error("Brevo configuration is missing.")

        return False

    payload = {

        "sender": {
            "name": sender_name,
            "email": sender_email
        },

        "to": [
            {
                "email": receiver_email,
                "name": "Homeland Builders"
            }
        ],

        "subject": subject,

        "htmlContent": html_content

    }

    if reply_to:

        payload["replyTo"] = {
            "email": reply_to
        }

    headers = {

        "accept": "application/json",

        "api-key": api_key,

        "content-type": "application/json"

    }

    try:

        response = requests.post(

            BREVO_API_URL,

            json=payload,

            headers=headers,

            timeout=15

        )

        response.raise_for_status()

        logger.info("Brevo email sent successfully.")

        return True

    except requests.RequestException:

        logger.exception("Brevo email sending failed.")

        return False


# ==========================================================
# COMMON EMAIL DESIGN
# ==========================================================

def get_email_template(title, subtitle, content):

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>

    <body style="
        margin:0;
        padding:0;
        background:#f4f6fa;
        font-family:Arial,sans-serif;
    ">

        <table width="100%" cellpadding="0" cellspacing="0"
               style="padding:30px 10px;">

            <tr>
                <td align="center">

                    <table width="600" cellpadding="0" cellspacing="0"
                           style="
                               max-width:600px;
                               background:#ffffff;
                               border-radius:10px;
                               overflow:hidden;
                           ">

                        <!-- HEADER -->

                        <tr>
                            <td style="
                                background:#172554;
                                padding:30px;
                                text-align:center;
                            ">

                                <h1 style="
                                    color:#ffffff;
                                    margin:0;
                                    font-size:24px;
                                ">
                                    HOMELAND BUILDERS
                                </h1>

                                <p style="
                                    color:#cbd5e1;
                                    margin:10px 0 0;
                                    font-size:14px;
                                ">
                                    {subtitle}
                                </p>

                            </td>
                        </tr>

                        <!-- CONTENT -->

                        <tr>
                            <td style="padding:30px;">

                                <h2 style="
                                    color:#172554;
                                    font-size:20px;
                                ">
                                    {title}
                                </h2>

                                {content}

                            </td>
                        </tr>

                        <!-- FOOTER -->

                        <tr>
                            <td style="
                                background:#f1f5f9;
                                padding:20px;
                                text-align:center;
                            ">

                                <p style="
                                    color:#64748b;
                                    font-size:12px;
                                ">
                                    This is an automated notification
                                    from Homeland Builders.
                                </p>

                                <p style="
                                    color:#172554;
                                    font-weight:bold;
                                ">
                                    Homeland Builders
                                </p>

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>

        </table>

    </body>
    </html>
    """


# ==========================================================
# ENQUIRY EMAIL NOTIFICATION
# ==========================================================

def send_enquiry_notification(enquiry):

    content = f"""
        <p style="
            color:#555;
            font-size:14px;
            line-height:24px;
        ">
            A new project enquiry has been submitted
            through your website.
        </p>

        <table width="100%" cellpadding="12" cellspacing="0"
               style="
                   border-collapse:collapse;
                   font-size:14px;
               ">

            <tr style="background:#f8fafc;">
                <td><strong>Customer Name</strong></td>
                <td>{escape(enquiry.full_name)}</td>
            </tr>

            <tr>
                <td><strong>Email Address</strong></td>
                <td>{escape(enquiry.email)}</td>
            </tr>

            <tr style="background:#f8fafc;">
                <td><strong>Project Type</strong></td>
                <td>{escape(enquiry.project_type.name)}</td>
            </tr>

            <tr>
                <td><strong>Submitted On</strong></td>
                <td>{format_indian_datetime(enquiry.created_at)}</td>
            </tr>

        </table>

        <p style="
            margin-top:25px;
            color:#555;
            font-size:14px;
            line-height:24px;
        ">
            Please contact the customer to discuss
            their project requirements.
        </p>
    """

    html_content = get_email_template(

        title="New Project Enquiry Received!",

        subtitle="Project Enquiry Notification",

        content=content

    )

    return send_brevo_email(

        subject="New Project Enquiry - Homeland Builders",

        html_content=html_content,

        reply_to=enquiry.email

    )


# ==========================================================
# CONTACT EMAIL NOTIFICATION
# ==========================================================

def send_contact_notification(contact):

    content = f"""
        <p style="
            color:#555;
            font-size:14px;
            line-height:24px;
        ">
            A customer has submitted a new contact request
            through your website.
        </p>

        <table width="100%" cellpadding="12" cellspacing="0"
               style="
                   border-collapse:collapse;
                   font-size:14px;
               ">

            <tr style="background:#f8fafc;">
                <td><strong>Customer Name</strong></td>
                <td>{escape(contact.full_name)}</td>
            </tr>

            <tr>
                <td><strong>Email Address</strong></td>
                <td>{escape(contact.email)}</td>
            </tr>

            <tr style="background:#f8fafc;">
                <td><strong>Project Location</strong></td>
                <td>{escape(contact.project_location)}</td>
            </tr>

            <tr>
                <td><strong>Project Type</strong></td>
                <td>{escape(contact.project_type.name)}</td>
            </tr>

            <tr style="background:#f8fafc;">
                <td><strong>Estimated Budget</strong></td>
                <td>{escape(contact.get_estimated_budget_display())}</td>
            </tr>

            <tr>
                <td><strong>Project Brief</strong></td>
                <td>
                    {escape(contact.project_brief)}
                </td>
            </tr>

            <tr style="background:#f8fafc;">
                <td><strong>Submitted On</strong></td>
                <td>{format_indian_datetime(contact.created_at)}</td>
            </tr>

        </table>

        <p style="
            margin-top:25px;
            color:#555;
            font-size:14px;
            line-height:24px;
        ">
            Please review the project requirements
            and contact the customer.
        </p>
    """

    html_content = get_email_template(

        title="New Contact Request Received!",

        subtitle="Contact Form Notification",

        content=content

    )

    return send_brevo_email(

        subject="New Contact Request - Homeland Builders",

        html_content=html_content,

        reply_to=contact.email

    )
