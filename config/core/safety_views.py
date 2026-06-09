from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from logs.models import AttendanceRecord
from device.models import Contractors, ContractorReport
from datetime import date, timedelta

def safety_dashboard(request):
    log_queryset = AttendanceRecord.objects.all().order_by('-create_time')
    paginator = Paginator(log_queryset, 20)
    page_number = request.GET.get('page')
    records = paginator.get_page(page_number)

    # ==============================
    # CONTRACTOR EXPIRY LOGIC
    # ==============================
    today = date.today()
    near_expiry_limit = today + timedelta(days=30)

    expired_contractors = Contractors.objects.filter(
        expiry_date__lt=today
    )

    near_expiry_contractors = Contractors.objects.filter(
        expiry_date__gte=today,
        expiry_date__lte=near_expiry_limit
    )

    total_contractors = Contractors.objects.all().count()
    total_blocked = Contractors.objects.filter(type=3).count()

    return render(request, 'safety/safety_dashboard.html', {
        "records": records,

        # logs
        "records": records,

        # contractors stats
        "total_contractors": total_contractors,
        "total_blocked": total_blocked,

        # expiry tracking
        "expired_contractors": expired_contractors,
        "near_expiry_contractors": near_expiry_contractors,
    })

def safety_contractors(request):
    contractors = Contractors.objects.all()
    return render(request, 'safety/safety_contractors.html',{
        "contractors": contractors
    })

def safety_contractors_view(request, id):
    contractor = get_object_or_404(Contractors, id=id)

    return render(request, 'safety/safety_contractor_view.html', {
        'contractor':contractor
    })

def safety_contractors_report(request):
    contractors = Contractors.objects.all()
    return render(request, 'safety/safety_contractor_reports.html', {
        "contractors":contractors
    })

def contractor_report_create(request):
    if request.method == "POST":
        contractor_id = request.POST.get("contractor_id")
        infraction_type = request.POST.get("infraction_type")
        description = request.POST.get("description")

        contractor = get_object_or_404(Contractors, id=contractor_id)

        ContractorReport.objects.create(
            contractor=contractor,
            infraction_type=infraction_type,
            description=description
        )

        return redirect('safety_contractors_report')  # or wherever you want

    return redirect('safety_contractors_report')