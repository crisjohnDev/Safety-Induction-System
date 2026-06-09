import platform
import subprocess
import base64
import requests
from datetime import datetime, date, timedelta
import pytz
from requests.auth import HTTPBasicAuth
from .models import Contractors, Device
from logs.models import AttendanceRecord
from django.utils.dateparse import parse_datetime

def is_device_online(ip):
    param = "-n" if platform.system().lower() == "windows" else "-c"

    command = ["ping", param, "1", ip]

    return subprocess.call(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    ) == 0

def image_to_base64(image_field):
    if not image_field:
        return None

    try:
        image_field.open()
        encoded = base64.b64encode(image_field.read()).decode("utf-8")
        image_field.close()

        return encoded.strip().replace("\n", "").replace("\r", "")

    except Exception as e:
        print(f"[IMAGE ERROR] {e}")
        return None
    
def sync_all():
    sync_expiring_contractors()
    sync_attendance_records()

    contractors = Contractors.objects.all()

    for contractor in contractors:
        sync_contractor(contractor)
        sync_contractor_face(contractor)

def sync_contractor(contractor):
    payload = {
        "name": contractor.name,
        "sn": contractor.sn,
        "verifyStyle": contractor.verifyStyle,
        "type": contractor.type,
    }

    for device in Device.objects.all():
        try:
            response = requests.post(
                f"http://{device.ip_address}:8090/cgi-bin/js/person/merge",
                json=payload,
                auth=HTTPBasicAuth("admin", "123456"),
                timeout=10
            )

            print(
                f"{device.ip_address} -> "
                f"{response.status_code} -> "
                f"{response.text}"
            )

        except Exception as e:
            print(f"{device.ip_address} -> ERROR: {e}")

def delete_contractor_sync(contractor):
    payload = {
        "sn": contractor.sn
    }

    for device in Device.objects.all():
        try:
            response = requests.post(
                f"http://{device.ip_address}:8090/cgi-bin/js/person/delete",
                json=payload,
                auth=HTTPBasicAuth("admin", "123456"),
                timeout=10
            )

            print(
                f"[DELETE] {device.ip_address} -> "
                f"{response.status_code} -> "
                f"{response.text}"
            )

        except Exception as e:
            print(f"[DELETE] {device.ip_address} -> ERROR: {e}")

def sync_contractor_face(contractor):
    """
    Sync ONLY face image to device
    Endpoint: /cgi-bin/js/face/merge
    """

    img_base64 = image_to_base64(contractor.image)

    if not img_base64:
        print(f"[FACE SYNC ERROR] No image for {contractor.sn}")
        return

    payload = {
        "personSn": contractor.sn,
        "imgBase64": img_base64
    }

    for device in Device.objects.all():
        try:
            response = requests.post(
                f"http://{device.ip_address}:8090/cgi-bin/js/face/merge",
                json=payload,
                auth=HTTPBasicAuth("admin", "123456"),
                timeout=15,
                headers={"Content-Type": "application/json"}
            )

            print(
                f"[FACE SYNC] {device.ip_address} -> "
                f"{response.status_code} -> "
                f"{response.text}"
            )

        except Exception as e:
            print(f"[FACE SYNC ERROR] {device.ip_address} -> {e}")


def delete_contractor_face_sync(contractor):
    payload = {
        "sn": contractor.sn
    }

    for device in Device.objects.all():
        try:
            response = requests.post(
                f"http://{device.ip_address}:8090/cgi-bin/js/face/delete",
                json=payload,
                auth=HTTPBasicAuth("admin", "123456"),
                timeout=10
            )

            print(
                f"[FACE DELETE] {device.ip_address} -> "
                f"{response.status_code} -> "
                f"{response.text}"
            )

        except Exception as e:
            print(
                f"[FACE DELETE] {device.ip_address} -> ERROR: {e}"
            )

def sync_attendance_records():

    payload = {
        "recordType": 1,
        "index": 1,
        "length": 20,
        "order": 0
    }

    for device in Device.objects.all():

        try:
            response = requests.post(
                f"http://{device.ip_address}:8090/cgi-bin/js/record/findList",
                json=payload,
                auth=HTTPBasicAuth("admin", "123456"),
                timeout=15
            )

            if response.status_code != 200:
                print(f"[ATTENDANCE] {device.ip_address} -> FAILED")
                continue

            data = response.json()
            records = data.get("data", [])

            for record in records:

                person_sn = record.get("personSn")
                timestamp = record.get("createTime")

                if not person_sn or not timestamp:
                    continue

                contractor = Contractors.objects.filter(sn=person_sn).first()

                # ❌ skip if no contractor OR type 3
                if not contractor or contractor.type == 3:
                    continue

                # ✅ SAFE UTC CONVERSION
                create_time = datetime.fromtimestamp(
                    timestamp / 1000,
                    tz=pytz.UTC
                )

                AttendanceRecord.objects.get_or_create(
                    contractor=contractor,
                    person_sn=person_sn,
                    create_time=create_time,
                    defaults={
                        "person_name": record.get("personName", ""),
                        "check_img_url": record.get("checkImgUrl", ""),
                        "device_ip": device.ip_address,
                    }
                )

        except Exception as e:
            print(f"[ATTENDANCE ERROR] {device.ip_address} -> {e}")


def sync_expiring_contractors():

    six_months_from_now = date.today() + timedelta(days=180)

    contractors = Contractors.objects.filter(
        expiry_date__isnull=False,
        expiry_date__lte=six_months_from_now
    )

    for contractor in contractors:

        payload = {
            "name": contractor.name,
            "sn": contractor.sn,
            "verifyStyle": contractor.verifyStyle,
            "type": 3
        }

        for device in Device.objects.all():
            try:
                response = requests.post(
                    f"http://{device.ip_address}:8090/cgi-bin/js/person/merge",
                    json=payload,
                    auth=HTTPBasicAuth("admin", "123456"),
                    timeout=10
                )

                print(
                    f"[EXPIRY SYNC] {device.ip_address} -> "
                    f"{response.status_code} -> "
                    f"{response.text}"
                )

            except Exception as e:
                print(
                    f"[EXPIRY SYNC] {device.ip_address} -> ERROR: {e}"
                )



