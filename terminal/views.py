from django.shortcuts import render
from django.http import JsonResponse
from webauthn import generate_authentication_options
import json

def index(request):
    return render(request, 'index.html')

def prepare_ssh(request):
    if request.method == "POST":
        data = json.loads(request.body)
        request.session['ssh_creds'] = {
            'username': data.get('username'),
            'ip': data.get('ip'),
            'password': data.get('password')
        }
        # Forțăm salvarea sesiunii acum!
        request.session.modified = True
        request.session.save() 
        
        return JsonResponse({"status": "ready"})

def verify_biometric(request):
    # Aici telefonul a zis "OK, amprentă corectă"
    request.session['biometric_authenticated'] = True
    return JsonResponse({"status": "success"})