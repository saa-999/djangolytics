مشروع تحليل البيانات (باك-إند فقط) — README (AR)

مشروع Django خفيف لتحليل ملفات CSV / Excel / JSON.
لا يوجد Frontend منفصل — مجرد قوالب HTML من السيرفر.
المشروع مفتوح المصدر وسهل التشغيل محليًا.

الميزات

رفع وتحليل CSV / Excel / JSON

تلخيص سريع: معاينة، ملخص، فئات، ارتباطات، شذوذات، سلاسل زمنية

رسوم اختيارية: خريطة حرارة، Histogram، Box، Scatter، Line (مع تجميع)، Bar (مع تجميع)

دعم اللغات: الإنجليزية / العربية / الإسبانية

تحديد معدل الطلبات + ترويسات أمان (CSP, XFO, …)

المتطلبات

Python 3.10 أو أحدث

Django 5.x

مكتبات يجب تثبيتها:

numpy

pandas

matplotlib

Django

(اختياري لملفات Excel) openpyxl

مكتبات مدمجة مع بايثون (لا تُثبت): uuid, io, re, os, base64


Django>=5.0,<6
numpy>=1.24
pandas>=2.0
matplotlib>=3.8
openpyxl>=3.1  # اختياري

البنية (أهم المسارات)
WEB/
  manage.py
  WEB/                 # إعدادات/مسارات المشروع
  Home/                # الصفحة الرئيسية (en/ar/es)
  CSV/                 # تطبيق CSV
  Excel/               # تطبيق Excel
  Json/                # تطبيق JSON
  templates/           # قوالب HTML
  static/              # ملفات الستايل/الصور في التطوير
  staticfiles/         # ناتج collectstatic للإنتاج

إعداد Django (موجود أساسًا)

TEMPLATES['DIRS'] = [BASE_DIR / 'templates']

STATIC_URL = '/static/'

STATICFILES_DIRS = [BASE_DIR / 'static']

STATIC_ROOT = BASE_DIR / 'staticfiles'

أشياء ناقصة/مهمة تتأكد منها

إنشاء ملفات القوالب المستخدمة في الـ views:

templates/Home/home_en.html, home_ar.html, home_es.html

templates/CSV/CSV_en.html, CSV_ar.html, CSV_es.html

templates/Excel/Excel_en.html, Excel_ar.html, Excel_es.html

templates/JSON/JSON_en.html, JSON_ar.html, JSON_es.html

الملفات الثابتة: ضع CSS/JS/صورك داخل static/ واستخدم {% load static %} و {% static 'path' %}.

قاعدة البيانات والهجرات:

python manage.py makemigrations
python manage.py migrate


مستخدم الأدمن (اختياري):

python manage.py createsuperuser


للإنتاج:

انقل SECRET_KEY إلى متغير بيئة

DEBUG=False

ضبط ALLOWED_HOSTS

إضافة CSRF_TRUSTED_ORIGINS إذا كنت خلف بروكسي

جمع الملفات الثابتة:

python manage.py collectstatic

التشغيل (تطوير)
python manage.py runserver
# http://127.0.0.1:8000/

المسارات
الصفحة الرئيسية

/ → الإنجليزية

/home/en/ ، /home/ar/ ، /home/es/

CSV

الصفحات: /csv/en/ ، /csv/ar/ ، /csv/es/

الرفع: /csv/upload/?lang=en|ar|es

Excel

الصفحات: /excel/en/ ، /excel/ar/ ، /excel/es/

الرفع: /excel/upload/?lang=en|ar|es

JSON

الصفحات: /json/en/ ، /json/ar/ ، /json/es/

الرفع: /json/upload/?lang=en|ar|es

ملاحظات الأمان

الترويسات مفعلة: CSP، و X-Frame-Options=DENY، و X-Content-Type-Options=nosniff، و Referrer-Policy=same-origin.

صفحات Home تستخدم nonce للـ inline scripts/styles. لو أضفت سكربت/ستايل داخل القالب، اربطه بالمتغير csp_nonce.

ملاحظة Excel

في حال قراءة .xlsx عبر pandas/openpyxl ستحتاج تثبيت openpyxl.

حلول مشاكل شائعة

الستايل ما يطلع في الإنتاج: شغّل collectstatic وخلي السيرفر يخدم من staticfiles/، وتأكد من STATIC_URL.

أخطاء CSRF خلف بروكسي: عدّل CSRF_TRUSTED_ORIGINS و ALLOWED_HOSTS.

ملفات كبيرة: فكّر برفع الحدود (DATA_UPLOAD_MAX_MEMORY_SIZE) والتأكد من فحوصات الحجم في validators.