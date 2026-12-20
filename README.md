# DrWalls — ESP32 Wi-Fi CSI Live Radar Package

حزمة كاملة جاهزة للتشغيل لمشروع **DrWalls** (كشف الحركة باستخدام **ESP32 Wi-Fi CSI**).

## محتويات الحزمة
1. **`drwalls_live.html`** — الداشبورد التفاعلي (Single-file HTML) بستايل Night-Vision:
   - اتصال مباشر عبر **Web Serial API** بسرعة **`921600 baud`**.
   - **Organic RF Halo Canvas** يعكس قيمة التذبذب الحقيقية (`jitter_value`) وحالة الحركة المستمرة.
   - فلتر تنعيم رياضي **EMA** قابل للتعديل.
   - أدوات تحكم مدمجة: **`Sensitivity`** (الافتراضي `0.45`)، **`Hold Time`**، **`Max Scale`**، زر **`RESET_BASELINE`**، **`GET_CFG AP`**.
   - **Demo Mode** لتجربة الواجهة بدون توصيل البوردة.
   - **تسجيل وتصدير البيانات (CSV Export)**.
2. **`drwalls_tune.py`** — سكريبت بايثون للمعايرة والمراقبة عبر `HMSCMD`.
3. **`sdkconfig.defaults`** — نسخة إعدادات مرجعية لـ ESP-IDF لتفعيل Wi-Fi CSI وسرعة `921600 baud`.
4. **`requirements.txt`** — مكتبة `pyserial`.

## التشغيل السريع
### 1. تشغيل الداشبورد (`drwalls_live.html`)
- افتح الملف باستخدام **Google Chrome** أو **Microsoft Edge** (يدعمان Web Serial API).
- تأكد من إغلاق أي Serial Monitor آخر شغال على `COM9`.
- اضغط **Connect ESP32** واختر البورت (`COM9` غالباً) بسرعة `921600`.
- لتجربة الواجهة فوراً بدون البوردة، اضغط **Demo Mode**.

### 2. تشغيل سكريبت المعايرة (`drwalls_tune.py`)
```bash
pip install -r requirements.txt
python drwalls_tune.py --port COM9 --sensitivity 0.45 --get-cfg
python drwalls_tune.py --port COM9 --monitor --log-csv session.csv
```

## أوامر بروتوكول `HMSCMD`
- `HMSCMD GET_CFG AP` — قراءة الإعدادات الحالية.
- `HMSCMD SET_CFG AP THRESH 0.45` — تعديل حساسية الحركة.
- `HMSCMD RESET_BASELINE` — إعادة المعايرة وتصفير خط الأساس.

## حل المشاكل الشائعة
- **البورت مشغول (Port busy):** اقفل VS Code Serial Monitor أو أي نافذة بايثون قبل الاتصال بالمتصفح.
- **الاتصال بيفصل فجأة:** جرب كابل USB أقصر/أصلي وتأكد إن التغذية مستقرة على `921600 baud`.
- **الشاشة سوداء أو فاضية:** استخدم Chrome/Edge محدث، أو اضغط **Demo Mode** للتأكد من الرسم.
