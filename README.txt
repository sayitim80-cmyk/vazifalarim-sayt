VAZIFALARIM SAYTI

Imkoniyatlar: ro‘yxatdan o‘tish, kirish, har bir foydalanuvchiga alohida vazifalar,
vazifa qo‘shish/o‘chirish/qidirish, bajarilgan deb belgilash, telefon va noutbukga mos dizayn.

Kompyuterda:
1) pip install -r requirements.txt
2) python app.py
3) http://127.0.0.1:5000 manzilini oching.

Render'ga joylash:
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
Render PostgreSQL bazasini yarating va uning URL manzilini Web Service'da
DATABASE_URL o‘zgaruvchisiga kiriting. SECRET_KEY uchun maxfiy tasodifiy qiymat belgilang.

Telefon va noutbukda bir xil vazifalarni ko‘rish uchun ikkala qurilmada ham
saytga bir xil akkaunt bilan kiring. Internetdagi ma'lumotlar saqlanishi uchun
doimiy PostgreSQL bazasi kerak; lokal SQLite fayli qurilmalararo sinxronlanmaydi.
