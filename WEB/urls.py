from django.contrib import admin
from django.urls import path

# Home
from Home.views import home_en, home_ar, home_es, send_message

# CSV
from CSV.views import upload_csv_view, csv_en, csv_ar, csv_es

# Excel
from Excel.views import upload_excel_view, excel_en, excel_ar, excel_es

# JSON
from Json.views import upload_json_view, json_en, json_ar, json_es




urlpatterns = [
    path('admin/', admin.site.urls),

    # ===== Home =====
    path('', home_en, name='home_en'),          
    path('home/en/', home_en, name='home_en'),
    path('home/ar/', home_ar, name='home_ar'),
    path('home/es/', home_es, name='home_es'),

    path('send_message/', send_message, name='send_message'),

    # ===== Upload endpoints =====
    path('csv/upload/', upload_csv_view, name='csv_upload'),
    path('excel/upload/', upload_excel_view, name='excel_upload'),
    path('json/upload/', upload_json_view, name='json_upload'),


    # CSV
    path('csv/en/', csv_en, name='csv_en'),
    path('csv/ar/', csv_ar, name='csv_ar'),
    path('csv/es/', csv_es, name='csv_es'),

    # Excel
    path('excel/en/', excel_en, name='excel_en'),
    path('excel/ar/', excel_ar, name='excel_ar'),
    path('excel/es/', excel_es, name='excel_es'),

    path('json/en/', json_en, name='json_en'),
    path('json/ar/', json_ar, name='json_ar'),
    path('json/es/', json_es, name='json_es'),
 
 

 
] 
