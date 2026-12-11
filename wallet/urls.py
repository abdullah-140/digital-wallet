from django.urls import path
from core.views import page, endpoint
urlpatterns=[path('',page,{'name':'index.html'}),path('verify.html',page,{'name':'verify.html'}),path('app.css',page,{'name':'app.css'}),path('app.bundle.js',page,{'name':'app.bundle.js'}),path('sw.js',page,{'name':'sw.js'}),path('manifest.json',page,{'name':'manifest.json'}),path('icon.svg',page,{'name':'icon.svg'}),path('api/<str:action>/',endpoint)]
