# 11Laptops: Beginner Guide

Yeh guide batati hai ki aam changes ke liye kaunsi file kholni hai. Ek baar mein ek hi cheez badlo, phir browser refresh karke dekho.

## Website ka flow

**URL → view → database → template → CSS/JavaScript**

- URL batata hai kaunsa page khulega: `market/urls.py`
- View page ka data aur rules tay karta hai: `market/views.py`
- Model database mein saved cheezen batata hai: `market/models.py`
- Template page ka HTML banata hai: `templates/market/`
- CSS look badalta hai: `static/project.css`, `static/theme.css`
- JavaScript browser ke clicks aur interactions sambhalta hai: `static/app.js`

## Common changes

| Mujhe yeh badalna hai | Yeh file kholo |
| --- | --- |
| Page ka heading, button ya help text | Us page ki file, jaise `templates/market/finder.html` |
| Laptop card par dikhne wali details | `templates/market/_laptop_card.html` |
| Rang, spacing ya card design | `static/project.css` |
| Finder ke RAM, storage, processor ya graphics options | `market/views.py` mein `RAM_OPTIONS`, `STORAGE_OPTIONS`, `PROCESSOR_PATTERNS`, `GPU_PATTERNS` |
| Finder ka filter/ranking behavior | `market/views.py` mein `finder()` |
| Browse/search behavior | `market/views.py` mein `browse()` |
| Compare behavior | `market/views.py` mein `compare()` |
| Database mein laptop kaunse fields mein save hota hai | `market/models.py` mein `Laptop` |
| Signup ke fields aur checks | `market/forms.py` |
| Admin mein kaunse fields dikhte hain | `market/admin.py` |
| ML model train karna | `train_models.py`; easy explanation `ML_GUIDE.md` |
| Workbook se laptop data lana | `market/management/commands/import_laptop_dataset.py` |

## Laptop data update karna

Naya laptop add/edit karne ka simple tareeka: `/admin/` kholo, **Laptops** select karo, aur form mein values bharo. Catalog ke photos bhi laptop ke admin form se add hote hain.

Dataset import karne ke liye terminal mein project folder se:

```powershell
.\.venv\Scripts\python.exe manage.py import_laptop_dataset "C:\path\to\Laptops.xlsx"
```

Import se pehle workbook ki copy bana lo. Import command existing rows ko source-row number se update karta hai, bina price wale rows skip karta hai, aur priced laptops ke liye Amazon search link banata hai.

## Apna change check karna

1. Sirf us file ko badlo jo upar wali table mein di hai.
2. Django code/settings badle hon to server restart karo. CSS/template ke liye browser mein hard refresh (`Ctrl+Shift+R`) karo.
3. Terminal mein yeh basic check chalao:

```powershell
.\.venv\Scripts\python.exe manage.py check
```

## In files ko bina zaroorat edit mat karo

- `market/migrations/`: Django database changes ki history. Model field badalne ke baad migration **generate** hoti hai; purani migration ko manually edit mat karo.
- `price_model.pkl`, `purpose_model.pkl`: trained models. Inhe text editor mein edit nahi karte; `train_models.py` se dobara train karte hain.
- `.env`: local database/API settings. Is file ke passwords/API keys kisi ke saath share mat karo.

## ML ko simple tarah se samjho

- Price model laptop specs se ek **approximate price** nikalta hai.
- Purpose model laptop kis kaam ke liye theek hai, uska label predict karta hai.
- Dono purane training data se seekhte hain; yeh aaj ke live store prices nahi batate.
- Code aur model training steps `ML_GUIDE.md` mein samjhaaye gaye hain.
