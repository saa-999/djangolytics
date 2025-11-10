# Home/views.py
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from .models import Message
import time
import secrets  

def _secure(resp, nonce=None):
  
    csp = "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'"
    if nonce:
        csp += f"; script-src 'self' 'nonce-{nonce}'"
        csp += f"; style-src 'self' 'nonce-{nonce}'"
    else:
        csp += "; script-src 'self'; style-src 'self'"
    resp['Content-Security-Policy'] = csp
    resp['X-Content-Type-Options'] = 'nosniff'
    resp['X-Frame-Options'] = 'DENY'
    resp['Referrer-Policy'] = 'same-origin'
    return resp

def Home(request):
    return redirect('home_en')

def send_message(request):

    ...

def home_en(request):
    nonce = secrets.token_urlsafe(16)
    ctx = {'lang': 'en', 'page': 'home', 'csp_nonce': nonce}
    resp = render(request, 'Home/home_en.html', ctx)
    return _secure(resp, nonce)

def home_ar(request):
    nonce = secrets.token_urlsafe(16)
    ctx = {'lang': 'ar', 'page': 'home', 'csp_nonce': nonce}
    resp = render(request, 'Home/home_ar.html', ctx)
    return _secure(resp, nonce)

def home_es(request):
    nonce = secrets.token_urlsafe(16)
    ctx = {'lang': 'es', 'page': 'home', 'csp_nonce': nonce}
    resp = render(request, 'Home/home_es.html', ctx)
    return _secure(resp, nonce)
