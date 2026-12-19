<div align="center">

# Duck V2ray — Lite

### کلاینت سبک و فارسی Xray برای ویندوز

مدیریت اشتراک‌ها • تست واقعی سرورها • اتصال با یک کلیک • نمایش زنده سرعت و مصرف

<p>
  <img src="https://img.shields.io/badge/Windows-7%20to%2011-0078D6?style=flat-square" alt="Windows 7 to 11">
  <img src="https://img.shields.io/badge/Python-3-3776AB?style=flat-square" alt="Python 3">
  <img src="https://img.shields.io/badge/GUI-PyQt5-41CD52?style=flat-square" alt="PyQt5">
  <img src="https://img.shields.io/badge/Core-Xray-1f6feb?style=flat-square" alt="Xray">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT">
  <a href="https://t.me/DuckWe2ray"><img src="https://img.shields.io/badge/Telegram-DuckWe2ray-26A5E4?style=flat-square" alt="Telegram"></a>
</p>

</div>

---

<div align="center">

## تصاویر برنامه

<table>
  <tr>
    <td align="center"><img src="slide/d1.png" alt="آبی نئونی"><br><sub>آبی نئونی</sub></td>
    <td align="center"><img src="slide/d2.png" alt="سبز نئونی"><br><sub>سبز نئونی</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="slide/d3.png" alt="قرمز نئونی"><br><sub>قرمز نئونی</sub></td>
    <td align="center"><img src="slide/d4.png" alt="زرد نئونی"><br><sub>زرد نئونی</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="slide/d5.png" alt="بنفش نئونی"><br><sub>بنفش نئونی</sub></td>
    <td align="center"><img src="slide/d6.png" alt="صورتی سایبری"><br><sub>صورتی سایبری</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="slide/d7.png" alt="نارنجی غروب"><br><sub>نارنجی غروب</sub></td>
    <td align="center"><img src="slide/d8.png" alt="فیروزه‌ای اقیانوسی"><br><sub>فیروزه‌ای اقیانوسی</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="slide/d9.png" alt="دراکولا"><br><sub>دراکولا</sub></td>
    <td align="center"><img src="slide/d10.png" alt="نیمه‌شب ایندیگو"><br><sub>نیمه‌شب ایندیگو</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="slide/d11.png" alt="گرافیت نقره‌ای"><br><sub>گرافیت نقره‌ای</sub></td>
    <td></td>
  </tr>
</table>

</div>

---

<div dir="rtl">

## درباره‌ی پروژه

**Duck V2ray — Lite** یک کلاینت دسکتاپ با رابط کاملاً فارسی است که روی هسته‌ی **Xray** ساخته شده. هدفش ساده است: همه‌ی کارهای روزمره، از افزودن اشتراک و تست سرورها تا اتصال و دیدن مصرف، در یک پنجره‌ی سبک و بدون شلوغی انجام شود.

- **ساخته‌شده با هوش مصنوعی:** این برنامه به‌طور کامل با کمک هوش مصنوعی نوشته و بهینه شده است.
- **ویندوز ۷ تا ۱۱:** برای اجرا روی ویندوز ۷، ۸، ۱۰ و ۱۱ طراحی و بهینه شده است.
- **بدون دردسر DLL:** هسته‌ی Xray و فایل‌های مورد نیازش (`xray.exe` ، `wintun.dll` ، `geoip.dat` ، `geosite.dat`) داخل پوشه‌ی `core` همراه پروژه است؛ لازم نیست چیزی جداگانه دانلود یا کنار برنامه کپی کنید.
- **بدون گیر کردن پروکسی:** قبل از اتصال، تنظیمات پروکسی ویندوز پشتیبان‌گیری می‌شود و هنگام قطع اتصال برمی‌گردد. اگر برنامه ناگهانی بسته شود، در اجرای بعدی بازگردانی انجام می‌شود تا پروکسی سیستم روی حالت خراب نماند.
- **متن‌باز:** کد در دسترس همه است و هر کسی می‌تواند خودش بیلد بگیرد.

> [!NOTE]
> کیفیت اتصال به سرور، نوع کانفیگ و شرایط شبکه بستگی دارد و از کنترل برنامه خارج است.

## امکانات

| امکان | توضیح |
|:--|:--|
| مدیریت Subscription | افزودن، به‌روزرسانی و حذف اشتراک‌ها از پنل کناری |
| پروتکل‌ها | VMess ، VLESS ، Trojan ، Shadowsocks |
| Transport و امنیت | TCP ، WS ، gRPC ، HTTP/2 ، HTTPUpgrade ، XHTTP ، mKCP ، QUIC به‌همراه TLS و REALITY |
| تست سرورها | پینگ TCP و تست واقعی از داخل تونل با Cloudflare ، Google و YouTube، به‌صورت چندنخی |
| وضعیت سرورها | کارا ، فقط TCP ، مرده؛ با رنگ‌بندی جدا |
| اتصال یک‌کلیکی | اجرای Xray و روشن کردن پروکسی سیستم |
| نمودار زنده | سرعت لحظه‌ای دانلود و آپلود و مصرف نشست |
| تاریخچه مصرف | مصرف هر سرور و مجموع همه‌ی سرورها |
| ایمپورت و اکسپورت | ورود و خروج کانفیگ‌ها با فایل TXT |
| پرچم کشورها | نمایش آفلاین پرچم کنار هر سرور |
| ۱۱ تم | از نئونی تا دراکولا و گرافیت (تصاویر بالا) |
| بررسی آپدیت | چک خودکار و بی‌مزاحمت + دکمه‌ی بررسی دستی |
| لاگ هوشمند | فارسی راست‌چین، ارور انگلیسی چپ‌چین و دکمه‌ی «جزئیات» با متن قابل کپی |

## راهنمای سریع

1. برنامه را اجرا کنید.
2. روی **افزودن ساب** بزنید و لینک اشتراک را وارد کنید.
3. با **تست همه** سرورها را بسنجید.
4. یک سرور انتخاب کنید و **اتصال** را بزنید.
5. سرعت و مصرف را زنده ببینید و در پایان **قطع** را بزنید.

## نصب و اجرا از سورس

### پیش‌نیازها

- ویندوز ۷ یا جدیدتر
- Python 3 (هنگام نصب گزینه‌ی Add Python to PATH را فعال کنید)

</div>

```bat
git clone https://github.com/DuckJust/DuckV2RayLite.git
cd DuckV2RayLite

python -m pip install PyQt5 requests
python main.py
```

<div dir="rtl">

> [!TIP]
> **ویندوز ۷:** از Python 3.8 استفاده کنید (آخرین نسخه‌ای که رسماً ویندوز ۷ را پشتیبانی می‌کند). اگر آخرین نسخه‌ی PyQt5 بالا نیامد، نسخه‌ی قدیمی‌تر را نصب کنید: `python -m pip install PyQt5==5.15.2 requests`

اگر چند نسخه‌ی Python دارید، نصب کتابخانه‌ها و اجرای برنامه را با همان یک مفسر انجام دهید.

## ساخت فایل اجرایی (Build)

برای ساخت نسخه‌ی `exe` که نیازی به نصب Python نداشته باشد، از PyInstaller استفاده کنید. دستورها را داخل پوشه‌ی پروژه اجرا کنید:

</div>

```bat
python -m pip install pyinstaller

pyinstaller --noconfirm --onedir --windowed --name DuckV2RayLite ^
  --add-data "core;core" --add-data "flags;flags" main.py
```

<div dir="rtl">

خروجی در مسیر `dist\DuckV2RayLite\` ساخته می‌شود و فایل `DuckV2RayLite.exe` همان‌جاست.

نکته‌های مهم بیلد:

- **حالت `--onedir` را استفاده کنید، نه `--onefile`.** برنامه تنظیمات و فایل‌های داده‌اش را کنار فایل‌های خودش ذخیره می‌کند و در حالت تک‌فایلی این اطلاعات در پوشه‌ی موقت می‌ماند و از بین می‌رود.
- پیش از بیلد مطمئن شوید `core\xray.exe` و پوشه‌ی `flags` سر جایشان هستند؛ دو گزینه‌ی `--add-data` آن‌ها را داخل خروجی کپی می‌کنند.
- برای ویندوز ۷، بیلد را با Python 3.8 انجام دهید.
- فایل‌های اجرایی ساخته‌شده با PyInstaller ممکن است توسط بعضی آنتی‌ویروس‌ها هشدار اشتباه بگیرند؛ این مشکل رایج است و به برنامه‌ی شما ربطی ندارد.
- اگر آیکون دلخواه دارید، گزینه‌ی `--icon youricon.ico` را به دستور اضافه کنید.

## ساختار پروژه

</div>

```text
DuckV2RayLite/
├── main.py               # نقطه‌ی شروع برنامه
├── main_window.py        # پنجره‌ی اصلی و عملکردهای آن
├── dialogs.py            # دیالوگ‌ها: افزودن ساب، جزئیات ساب، دریافت، تاریخچه
├── widgets.py            # نمودار سرعت، تایتل‌بار، منو، آیتم درخت
├── themes.py             # تم‌ها، استایل‌ها و تنظیمات
├── icons.py              # آیکون‌های برداری نئونی
├── storage.py            # ذخیره‌ی ساب‌ها و مصرف
├── updater.py            # بررسی آپدیت
├── core_runner.py        # بررسی xray و اجرای هسته
├── workers.py            # دریافت ساب و دانلود پرچم‌ها
├── error_handler.py      # نمایش خطاهای پیش‌بینی‌نشده
├── utils.py              # توابع کمکی فرمت و متن
├── app_config.py         # ثابت‌ها (نسخه، لینک‌ها، مسیر فایل‌ها)
├── xray_core.py          # ساخت کانفیگ Xray و اجرای هسته
├── sub_parser.py         # پارس لینک‌ها و Subscription
├── ping_test.py          # تست TCP و تست واقعی از داخل تونل
├── system_proxy.py       # پروکسی ویندوز + پشتیبان‌گیری
├── traffic_monitor.py    # آمار ترافیک از API داخلی Xray
├── flags.py              # مدیریت پرچم‌ها
├── version.txt           # اطلاعات آخرین نسخه برای چکر آپدیت
├── core/                 # xray.exe ، wintun.dll ، geoip.dat ، geosite.dat ، ...
├── flags/                # تصاویر پرچم کشورها
└── slide/                # تصاویر معرفی برنامه
```

<div dir="rtl">

پورت‌های داخلی: `SOCKS 10808` ، `HTTP 10809` ، `API 10811`

## انتشار نسخه‌ی جدید (مخصوص توسعه‌دهنده)

برنامه فایل `version.txt` را از شاخه‌ی `main` همین مخزن می‌خواند.

۱. مقدار `APP_VERSION` را در بالای `main.py` افزایش بدهید.
۲. فایل `version.txt` را به این شکل ویرایش کنید:

</div>

```text
1.0.0
download: https://github.com/DuckJust/DuckV2RayLite/releases
- رفع باگ‌ها
- اضافه شدن تم‌های جدید
```

<div dir="rtl">

خط اول شماره‌ی نسخه است، خط `download:` اختیاری است (اگر نباشد صفحه‌ی Releases باز می‌شود) و بقیه‌ی خطوط به‌عنوان توضیح تغییرات نمایش داده می‌شود. پیام چک خودکار برای هر نسخه فقط یک‌بار نشان داده می‌شود.

## فایل‌های داده

| فایل | کاربرد |
|:--|:--|
| `subscriptions.json` | اشتراک‌ها و سرورها |
| `consumption.json` | تاریخچه‌ی مصرف |
| `settings.json` | تم انتخابی و آخرین سرور متصل |
| `proxy_backup.json` | پشتیبان تنظیمات پروکسی ویندوز |
| `core/config.json` و `core/xray.log` | کانفیگ و لاگ هسته‌ی Xray |

## عیب‌یابی

- **`xray.exe` پیدا نشد:** وجود `core\xray.exe` را بررسی کنید.
- **پورت‌ها اشغال است:** برنامه خودش Xray‌های باقی‌مانده را می‌بندد؛ دوباره «اتصال» را بزنید.
- **VLESS بدون TLS روی آدرس IP:** نسخه‌های جدید Xray این حالت را قبول نمی‌کنند؛ سروری با TLS یا Reality انتخاب کنید.
- **خطای نصب PyQt5:** ابتدا `python -m pip install --upgrade pip` را بزنید و دوباره نصب کنید.
- **پیام خطا بلند است:** روی دکمه‌ی **جزئیات** کنار لاگ بزنید و متن کامل را کپی کنید.

## امنیت و حریم خصوصی

- تنظیمات، سرورها و مصرف شما روی همین کامپیوتر ذخیره می‌شود.
- درخواست‌های شبکه‌ی برنامه شامل دریافت لینک‌های Subscription شما، تست سرورها و بررسی آپدیت از GitHub است.
- لینک Subscription شبیه رمز عبور است؛ آن را عمومی نکنید.
- کد متن‌باز است و می‌توانید خودتان بررسی کنید.

> [!IMPORTANT]
> این برنامه فقط یک ابزار کلاینت است و مسئولیت نحوه‌ی استفاده از آن بر عهده‌ی کاربر است.

## مشارکت

باگ دیدید یا ایده دارید؟ از بخش [Issues](https://github.com/DuckJust/DuckV2RayLite/issues) خبر بدهید یا Pull Request بفرستید. اگر پروژه به کارتان آمد، یک Star بدهید.

## تشکر

- [Xray-core](https://github.com/XTLS/Xray-core): هسته‌ی ارتباطی
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/): رابط گرافیکی
- [Wintun](https://www.wintun.net/): مجوز در `core/LICENSE-Wintun`

## درباره‌ی سازنده

| | |
|:--|:--|
| سازنده | **duckjust 6821** |
| تلگرام | [t.me/v2raypink](https://t.me/v2raypink) |
| گیت‌هاب | [github.com/DuckJust](https://github.com/DuckJust) |

## مجوز

این پروژه با مجوز **MIT** منتشر شده است؛ جزئیات در فایل [LICENSE](LICENSE).

</div>
