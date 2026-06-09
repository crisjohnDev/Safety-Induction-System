from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from device.utils import sync_all

# Create your views here.
def loading(request):
    return render(request, 'loading.html')

def sync_all_endpoint(request):
    if request.method == "POST":
        try:
            sync_all()
            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=500)

    return JsonResponse({"error": "Invalid method"}, status=400)


def login_view(request):
    return render(request, 'login.html')