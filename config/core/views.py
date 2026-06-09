from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
import base64
from django.core.files.base import ContentFile
from device.models import Device, Contractors, ContractorReport
from logs.models import AttendanceRecord
from datetime import date, timedelta
from device.utils import is_device_online, sync_contractor, delete_contractor_sync, sync_contractor_face, delete_contractor_face_sync, sync_attendance_records, sync_expiring_contractors, sync_all

def admin_dashboard(request):
    sync_expiring_contractors()

    devices = Device.objects.all()

    total_contractors = Contractors.objects.all().count()
    total_blocked = Contractors.objects.filter(type=3).count()

    today = date.today()
    near_expiry_limit = today + timedelta(days=30)

    # ❌ Already expired
    expired_contractors = Contractors.objects.filter(
        expiry_date__lt=today
    )

    # ⚠️ Expiring within 30 days
    near_expiry_contractors = Contractors.objects.filter(
        expiry_date__gte=today,
        expiry_date__lte=near_expiry_limit
    )

    for device in devices:
        device.status = is_device_online(device.ip_address)

    return render(request, 'administration/admin_dashboard.html', {
        'devices': devices,
        "total_contractors": total_contractors,
        "total_blocked": total_blocked,
        "expired_contractors": expired_contractors,
        "near_expiry_contractors": near_expiry_contractors,
    })

def device_status_api(request):
    data = []

    devices = Device.objects.all()

    for device in devices:
        data.append({
            "id": device.id,
            "status": is_device_online(device.ip_address)
        })

    return JsonResponse(data, safe=False)

def contractors_list(request):
    contractors = Contractors.objects.all()
    return render(request, 'administration/contractors_list.html', {
        'contractors':contractors
    })

def add_contractor(request):

    if request.method == "POST":

        name = request.POST.get("name")
        sn = request.POST.get("sn")
        expiry_date = request.POST.get("expiry_date")
        image_base64 = request.POST.get("image")

        image_file = None

        # Convert base64 → image file safely
        if image_base64 and ";base64," in image_base64:

            try:
                format, imgstr = image_base64.split(";base64,")
                ext = format.split("/")[-1]

                image_file = ContentFile(
                    base64.b64decode(imgstr),
                    name=f"{sn}.{ext}"
                )

            except Exception as e:
                print("Image conversion error:", e)
                image_file = None

        # Save contractor
        contractor = Contractors.objects.create(
            name=name,
            sn=sn,
            expiry_date=expiry_date,
            image=image_file
        )

        # Sync to device (IMPORTANT: pass correct image)
        sync_contractor(contractor)

        sync_contractor_face(contractor)

        return redirect("add_contractor")

    return render(request, "administration/contractors_form.html")

def update_contractor(request, id):
    contractor = get_object_or_404(Contractors, id=id)

    if request.method == "POST":
        contractor.name = request.POST.get("name")
        contractor.sn = request.POST.get("sn")
        contractor.expiry_date = request.POST.get("expiry_date")

        image_base64 = request.POST.get("image")

        if image_base64:
            format, imgstr = image_base64.split(';base64,')
            ext = format.split('/')[-1]

            contractor.image.save(
                f"{contractor.sn}.{ext}",
                ContentFile(base64.b64decode(imgstr)),
                save=False
            )

        contractor.save()
        sync_contractor(contractor)
        sync_contractor_face(contractor)

        return redirect("add_contractor")  # or your contractor list page

    return render(
        request,
        "administration/contractors_form.html",
        {"contractor": contractor}
    )

def view_contractor(request, id):
    contractor = get_object_or_404(Contractors, id=id)

    return render(
        request,
        'administration/contractor_view.html',
        {
            'contractor': contractor
        }
    )

def contractor_delete(request, id):
    contractor = get_object_or_404(Contractors, id=id)

    if request.method == 'POST':
        # 1. delete from all devices first
        delete_contractor_sync(contractor)
        delete_contractor_face_sync(contractor)

        # 2. delete from local database
        contractor.delete()

        return redirect('contractors_list')

    return redirect('contractors_list')

def device_list(request):
    devices = Device.objects.all()
    return render(request, 'administration/device_list.html', {'devices':devices})

def device_view(request):
    if request.method == 'POST':
        Device.objects.create(
            name=request.POST.get('name'),
            ip_address=request.POST.get('ip_address'),
            location=request.POST.get('location')
        )
        return redirect('device_list')
    return render(request, 'administration/device.html')

def device_edit(request, id):
    device = get_object_or_404(Device, id=id)

    if request.method == 'POST':
        device.name = request.POST.get('name')
        device.ip_address = request.POST.get('ip_address')
        device.location = request.POST.get('location')
        device.save()
        return redirect('device_list')
    return render(request, 'administration/device.html', {'device':device})

def device_delete(request, id):
    device = get_object_or_404(Device, id=id)

    if request.method == 'POST':
        device.delete()
        return redirect('device_list')
    return redirect('device_list')

def logs(request):

    # Sync latest records from devices
    sync_attendance_records()

    records = AttendanceRecord.objects.select_related(
        "contractor"
    ).order_by("-create_time")

    return render(
        request,
        "administration/logs.html",
        {
            "records": records
        }
    )


def reports(request):
    reports = ContractorReport.objects.all()
    return render(request, 'administration/reports.html', {
        "reports":reports
    })

def block_contractor_override(request):
    if request.method == "POST":
        contractor_id = request.POST.get("contractor_id")
        report_id = request.POST.get("report_id")
        reason = request.POST.get("lockout_reason")

        contractor = get_object_or_404(Contractors, id=contractor_id)

        # 🔴 THIS IS THE IMPORTANT PART
        contractor.type = 3
        contractor.save()

        # Optional: log it if you have reports
        if report_id:
            report = ContractorReport.objects.filter(id=report_id).first()
            if report:
                report.description += f"\n\n[LOCKOUT REASON]: {reason}"
                report.save()

        return redirect('contractors_list')

    return redirect('contractors_list')