import logging
import os
import resend

logger = logging.getLogger(__name__)

OTP_EXPIRE_MINUTES = int(os.getenv("OTP_EXPIRE_MINUTES", "15"))
RESET_TOKEN_EXPIRE_MINUTES = int(os.getenv("RESET_TOKEN_EXPIRE_MINUTES", "30"))
MAIL_FROM = os.getenv("MAIL_FROM", "no-reply@talentpulse.com")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")

if RESEND_API_KEY:
    resend.api_key = RESEND_API_KEY
else:
    resend.api_key = "re_dDEej4CD_9wULK1Np6YEkmQNn2xmZuECS"


def send_otp_email(email: str, otp: str, user_name: str = "User") -> bool:
    """Send OTP email using Resend."""
    try:
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Email Verification</h2>
                <p>Hi {user_name},</p>
                <p>Your one-time password (OTP) is:</p>
                <h1 style="color: #7c3aed; letter-spacing: 2px;">{otp}</h1>
                <p>This OTP will expire in {OTP_EXPIRE_MINUTES} minutes.</p>
                <p>If you did not request this OTP, please ignore this email.</p>
                <br/>
                <p>Best regards,<br/>TalentPulse Team</p>
            </body>
        </html>
        """

        resend.Emails.send({
            "from": MAIL_FROM,
            "to": email,
            "subject": "Your Email Verification OTP",
            "html": html_body,
        })

        logger.info("OTP email sent successfully to %s", email)
        return True

    except Exception as e:
        logger.error("Failed to send OTP email to %s: %s", email, str(e))
        return False


def send_login_otp_email(email: str, otp: str, user_name: str = "User") -> bool:
    """Send login OTP email using Resend."""
    try:
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Login Verification</h2>
                <p>Hi {user_name},</p>
                <p>Your login OTP is:</p>
                <h1 style="color: #28a745; letter-spacing: 2px;">{otp}</h1>
                <p>This OTP will expire in {OTP_EXPIRE_MINUTES} minutes.</p>
                <p>If you did not request this login, please ignore this email.</p>
                <br/>
                <p>Best regards,<br/>TalentPulse Team</p>
            </body>
        </html>
        """

        resend.Emails.send({
            "from": MAIL_FROM,
            "to": email,
            "subject": "Your Login Verification OTP",
            "html": html_body,
        })

        logger.info("Login OTP email sent successfully to %s", email)
        return True

    except Exception as e:
        logger.error("Failed to send login OTP email to %s: %s", email, str(e))
        return False


def send_password_reset_email(email: str, reset_token: str, user_name: str = "User") -> bool:
    """Send password reset email using Resend."""
    try:
        reset_link = f"https://app.talentpulse.com/reset-password?token={reset_token}"

        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Password Reset Request</h2>
                <p>Hi {user_name},</p>
                <p>We received a request to reset your password. Click the link below:</p>
                <p><a href="{reset_link}" style="background-color: #7c3aed; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Reset Password</a></p>
                <p>This link will expire in {RESET_TOKEN_EXPIRE_MINUTES} minutes.</p>
                <p>If you did not request this, please ignore this email.</p>
                <br/>
                <p>Best regards,<br/>TalentPulse Team</p>
            </body>
        </html>
        """

        resend.Emails.send({
            "from": MAIL_FROM,
            "to": email,
            "subject": "Password Reset Request",
            "html": html_body,
        })

        logger.info("Password reset email sent successfully to %s", email)
        return True

    except Exception as e:
        logger.error("Failed to send password reset email to %s: %s", email, str(e))
        return False


def send_welcome_email(email: str, user_name: str = "User") -> bool:
    """Send welcome email after successful registration."""
    try:
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Welcome to TalentPulse!</h2>
                <p>Hi {user_name},</p>
                <p>Thank you for registering with us. We're excited to have you on board!</p>
                <p>Your account is now active, and you can start tracking performance with us.</p>
                <p><a href="https://app.talentpulse.com" style="background-color: #7c3aed; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Visit Our App</a></p>
                <br/>
                <p>Best regards,<br/>TalentPulse Team</p>
            </body>
        </html>
        """

        resend.Emails.send({
            "from": MAIL_FROM,
            "to": email,
            "subject": "Welcome to TalentPulse!",
            "html": html_body,
        })

        logger.info("Welcome email sent successfully to %s", email)
        return True

    except Exception as e:
        logger.error("Failed to send welcome email to %s: %s", email, str(e))
        return False
