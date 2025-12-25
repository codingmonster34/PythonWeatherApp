import tkinter as tk
from tkinter import ttk,messagebox
import requests


API_KEY = "aaf2e9d461e2f2b786b41646d9a355b9"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

basliklar = {"Ankara": "TR","Londra": "GB","Paris": "FR","Berlin": "DE","Roma": "IT",
    "Madrid": "ES","Atina": "GR","Viyana": "AT","Moskova": "RU","Tokyo": "JP",
    "Pekin": "CN","Seul": "KR","Washington D.C.": "US","Ottawa": "CA","Brezilya": "BR",
    "Kahire": "EG","Yeni Delhi": "IN","Canberra": "AU","Amsterdam": "NL","Stockholm": "SE"}

sehir_ingilizcesi = {"Ankara": "Ankara","Londra": "London","Paris": "Paris","Berlin": "Berlin",
    "Roma": "Rome","Madrid": "Madrid","Atina": "Athens","Viyana": "Vienna","Moskova": "Moscow",
    "Tokyo": "Tokyo","Pekin": "Beijing","Seul": "Seoul","Washington D.C.": "Washington",
    "Ottawa": "Ottawa","Brezilya": "Brasilia","Kahire": "Cairo","Yeni Delhi": "New Delhi",
    "Canberra": "Canberra","Amsterdam": "Amsterdam","Stockholm": "Stockholm"}


def simge_sec(durum_kodu):
    if durum_kodu>=200 and durum_kodu<300:
        return ("[FIRTINA]","#9b59b6")
    elif durum_kodu>=300 and durum_kodu<400:
        return ("[YAGMUR]","#3498db")
    elif durum_kodu>=500 and durum_kodu<600:
        return ("[YAGMUR]","#2980b9")
    elif durum_kodu>=600 and durum_kodu<700:
        return ("[KAR]","#85c1e9")
    elif durum_kodu>=700 and durum_kodu<800:
        return ("[SIS]","#95a5a6")
    elif durum_kodu==800:
        return ("[GUNESLI]","#f39c12")
    elif durum_kodu>800:
        return ("[BULUTLU]","#7f8c8d")
    else:
        return ("[--]","#e74c3c")

def turkce_durum(description):
    ceviri = {"clear sky":"Açık hava","few clouds":"Az bulutlu",
        "scattered clouds":"Parçalı bulutlu","broken clouds":"Çok bulutlu",
        "shower rain":"Sağanak yağış","rain":"Yağmurlu","thunderstorm":"Fırtınalı",
        "snow":"Karlı","mist":"Sisli","overcast clouds":"Kapalı",
        "light rain":"Hafif yağmur","moderate rain":"Orta şiddetli yağmur",
        "heavy intensity rain":"Şiddetli yağmur","light snow":"Hafif kar",
        "fog":"Yoğun sis","haze":"Puslu"}
    return ceviri.get(description.lower(),description)


def hava_durumu_getir(sehir_adi):
    try:
        eng_sehir = sehir_ingilizcesi.get(sehir_adi,sehir_adi)
        ulke = basliklar.get(sehir_adi,"")

        params = {"q":f"{eng_sehir},{ulke}","appid":API_KEY,"units":"metric","lang":"en"}
        response = requests.get(BASE_URL,params=params,timeout=10)

        if response.status_code==200:
            data = response.json()
            return {"sicaklik":round(data["main"]["temp"]),
                "nem":data["main"]["humidity"],
                "durum":turkce_durum(data["weather"][0]["description"]),
                "durum_kodu":data["weather"][0]["id"],
                "hissedilen":round(data["main"]["feels_like"]),
                "ruzgar":data["wind"]["speed"]}
        elif response.status_code==401:
            return {"hata":"API anahtarı geçersiz! Lütfen geçerli bir API key girin."}
        else:
            return {"hata":f"Veri alınamadı (Kod: {response.status_code})"}
    except requests.exceptions.Timeout:
        return {"hata":"Bağlantı zaman aşımına uğradı!"}
    except requests.exceptions.ConnectionError:
        return {"hata":"İnternet bağlantısı yok!"}
    except Exception as e:
        return {"hata":f"Bir hata oluştu: {str(e)}"}


def goster_buton_click():
    secilen = sehir_combo.get()
    if not secilen:
        messagebox.showwarning("Uyarı","Lütfen bir şehir seçin!")
        return

    sonuc_label.config(text="Yükleniyor...")
    simge_label.config(text="...",fg="#333")
    ana_pencere.update()

    bilgi = hava_durumu_getir(secilen)

    if "hata" in bilgi:
        sonuc_label.config(text=bilgi["hata"])
        simge_label.config(text="X",fg="#e74c3c")
        detay_label.config(text="")
    else:
        sonuc_text = f"{secilen}\n\n"
        sonuc_text += f"Sıcaklık: {bilgi['sicaklik']}°C\n"
        sonuc_text += f"Durum: {bilgi['durum']}\n"
        sonuc_text += f"Nem: %{bilgi['nem']}"

        sonuc_label.config(text=sonuc_text)
        simge,renk = simge_sec(bilgi['durum_kodu'])
        simge_label.config(text=simge,fg=renk)
        detay_text = f"Hissedilen: {bilgi['hissedilen']}°C  |  Rüzgar: {bilgi['ruzgar']} m/s"
        detay_label.config(text=detay_text)



ana_pencere = tk.Tk()
ana_pencere.title("Dunya Baskentleri Hava Durumu")
ana_pencere.geometry("500x600")
ana_pencere.resizable(False,False)
ana_pencere.configure(bg="#e8f4f8")

baslik_label = tk.Label(ana_pencere,text="Hava Durumu",font=("Arial",24,"bold"),bg="#e8f4f8",fg="#2c3e50")
baslik_label.pack(pady=25)

secim_frame = tk.Frame(ana_pencere,bg="#e8f4f8")
secim_frame.pack(pady=10)

sehir_label = tk.Label(secim_frame,text="Şehir Seçin:",font=("Arial",12),bg="#e8f4f8")
sehir_label.pack()

sehir_combo = ttk.Combobox(secim_frame,values=list(basliklar.keys()),state="readonly",width=25,font=("Arial",11))
sehir_combo.pack(pady=5)
sehir_combo.set("Ankara")

goster_btn = tk.Button(ana_pencere,text="Hava Durumunu Göster",command=goster_buton_click,
    font=("Arial",12,"bold"),bg="#3498db",fg="white",padx=20,pady=8,cursor="hand2")
goster_btn.pack(pady=15)

sonuc_frame = tk.Frame(ana_pencere,bg="white",padx=30,pady=20)
sonuc_frame.pack(pady=15,padx=30,fill="both",expand=True)

simge_label = tk.Label(sonuc_frame,text="[HAVA]",font=("Arial",28,"bold"),bg="white",fg="#3498db")
simge_label.pack(pady=15)

sonuc_label = tk.Label(sonuc_frame,text="Bir sehir secip butona tiklayin",font=("Arial",14),bg="white",fg="#34495e",justify="center")
sonuc_label.pack(pady=15)

detay_label = tk.Label(sonuc_frame,text="",font=("Arial",10),bg="white",fg="#7f8c8d")
detay_label.pack()

alt_bilgi = tk.Label(ana_pencere,text="Emir Kaan Cati,Pendik Yetkinlik Geliştirme ve İstihdam Merkezi ",font=("Arial",8),bg="#e8f4f8",fg="#95a5a6")
alt_bilgi.pack(side="bottom",pady=10)


if __name__=="__main__":
    ana_pencere.mainloop()
