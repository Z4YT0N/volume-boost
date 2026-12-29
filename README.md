# صوت+ (Volume Boost)

A small Windows system-tray app that boosts system-wide volume up to 400%, through the preamp of Equalizer APO.

برنامج ديسكتوب صغير لويندوز يعيش في الـ **System Tray** ويعلّي صوت النظام كله
فوق الـ 100% (لحد 400%)، عن طريق التحكّم في **Preamp** الخاص بـ Equalizer APO.

## خطوة لازمة مرة واحدة: تثبيت Equalizer APO
البرنامج بيعتمد على Equalizer APO (مجاني) عشان يعالج صوت النظام:

1. حمّله من: https://sourceforge.net/projects/equalizerapo/files/latest/download
2. بعد التثبيت هيفتح **Configurator** — علّم على جهاز السماعات/الصوت بتاعك.
3. اعمل **Restart** للجهاز.

## التشغيل
```powershell
py -m pip install -r requirements.txt
py app.py
```
هتلاقي أيقونة في الـ tray (تحت يمين):
- **كليك يسار** → يفتح نافذة السلايدر (100%–400%).
- **كليك يمين** → سرعات جاهزة 150/200/300%، إعادة ضبط، خروج.
- اللون أخضر = التكبير شغّال، رمادي = 100% عادي.

> ملاحظة: ملف إعدادات APO داخل `Program Files`، فلو ظهرت رسالة صلاحيات،
> شغّل البرنامج كـ **Run as administrator**.

## تحذير
التكبير فوق ~200% بيبدأ يعمل **تشويه/تقطيع** في الصوت العالي أصلًا (تضخيم رقمي).
البرنامج بينبّهك، والحل الوحيد إنك تقلّل النسبة.

## تحويله لـ .exe (اختياري)
```powershell
py -m pip install pyinstaller
py -m PyInstaller --onefile --noconsole --name "VolumeBoost" app.py
```

## الملفات
| الملف             | الدور                                   |
|-------------------|-----------------------------------------|
| `boost_logic.py`  | تحويل النسبة ↔ ديسيبل                    |
| `apo_config.py`   | قراءة/كتابة سطر Preamp في config.txt     |
| `controller.py`   | الحالة (النسبة، تشغيل/إيقاف) + التطبيق   |
| `app.py`          | واجهة الـ tray + نافذة السلايدر          |
| `tests/`          | اختبارات الوحدات (20 اختبار)            |

## الاختبارات
```powershell
py -m unittest discover -s tests -p "test_*.py"
```

## License

[MIT](LICENSE)
