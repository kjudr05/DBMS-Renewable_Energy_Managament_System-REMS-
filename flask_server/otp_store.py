import time

otp_db = {}

def save_otp(email, otp):
    otp_db[email] = {
        "otp": otp,
        "time": time.time()
    }

def verify_otp(email, otp, expiry=300):
    if email not in otp_db:
        return False

    if time.time() - otp_db[email]["time"] > expiry:
        del otp_db[email]
        return False

    if otp_db[email]["otp"] == otp:
        del otp_db[email]
        return True

    return False
