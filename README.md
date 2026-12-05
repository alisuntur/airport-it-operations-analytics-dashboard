# Airport IT Operations Analytics Dashboard

**Data analytics portfolio | Python · Pandas · Streamlit · Plotly**

[English overview](#english-overview) · [Türkçe](#proje-hakkında) · [Dashboard](#dashboard-görselleri) · [Kurulum](#kurulum-ve-çalıştırma)

## English overview

An interactive IT service analytics dashboard designed around a simulated airport operations scenario. It transforms 10,000 synthetic tickets (53 fields, covering 2025) into operational KPIs and decision-support visualizations. The dataset does not represent any actual airport or company.

### Business questions and reported findings

| Business question | Reported result on the synthetic dataset |
|---|---|
| How large is the service workload? | 10,000 tickets; 8,205 closed and 1,795 active |
| How often is the resolution SLA met? | 76.75% of closed tickets with a recorded SLA outcome |
| How quickly are tickets resolved? | Mean resolution time: 12.76 hours for closed tickets |
| How often is the first-response target met? | 87.15% |
| Which categories warrant SLA review? | Server / Database: 41.33% breach rate; Baggage Systems: 39.01% |

These are previously reported descriptive results, not independently recalculated in this documentation revision. They illustrate a simulated business case, not real operational performance.

### Analytics workflow and architecture

```mermaid
flowchart LR
    A[CSV ticket dataset] --> B[Load and type conversion]
    B --> C[Schema and consistency checks]
    C --> D[Cached validated data]
    D --> E[Shared dashboard filters]
    E --> F[KPI calculations]
    E --> G[Plotly charts]
    F --> H[Streamlit dashboard]
    G --> H
```

- `app.py`: application entry point, cached loading, navigation and shared filters.
- `dashboard/data.py`: required-column checks, type conversion, business-rule validation, filter models and KPI calculations.
- `dashboard/pages.py`, `charts.py` and `ui.py`: dashboard presentation and interaction.
- `data/`: main CSV and supporting dimension tables.

### Quick start

Run from the repository root with Python 3.11+:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows PowerShell instructions are in the Turkish setup section below. Streamlit normally serves the application on http://localhost:8501.

### Scope and next steps

This is a descriptive analytics application, not a real-time ticket platform or a predictive ML system. Correlations do not establish causation; simulated costs and operational impacts depend on dataset assumptions. Proposed next steps include PostgreSQL and SQL-based analytics, reproducible data-quality tests, a Power BI report and a time-aware SLA prediction experiment with leakage controls.

## Türkçe dokümantasyon

Python, Pandas, Streamlit ve Plotly kullanılarak hazırlanmış bir havalimanı IT
operasyonları veri analizi projesidir.

## Dashboard Görselleri

### IT Operations Overview

Yıllık ticket eğilimi, ticket durumları, temel KPI'lar ve kritik olayların genel
görünümü.

![IT Operations Overview](screenshots/operations-overview.png)

### SLA & Service

SLA gecikmeleri, departman bazlı çözüm süreleri, ilk yanıt performansı ve kök
neden analizi.

![SLA and Service Analysis](screenshots/sla-service-analysis.png)

### Assets & Operational Impact

Terminal iş yükü, varlık analizi, vendor sonuçları ve operasyonel etki
göstergeleri.

![Assets and Operational Impact](screenshots/assets-operational-impact.png)

## Proje Hakkında

Bu projeyi lisans eğitimimin mezuniyet aşamasında, veri analizi alanında
geliştirdiğim becerileri gerçek bir iş problemine benzer bir senaryo üzerinden
göstermek amacıyla hazırladım.

Havalimanları; yolcu işlemleri, güvenlik, bagaj, ödeme sistemleri, uçuş bilgi
ekranları ve ağ altyapısı gibi birçok IT sisteminin aynı anda çalıştığı
operasyonel ortamlardır. Bu nedenle IT ticket verileri yalnızca teknik sorunları
değil, operasyon üzerindeki olası etkileri de değerlendirmek için kullanılabilir.

Projede 10.000 satırlık sentetik bir veri seti kullanılarak ticket yoğunluğu,
SLA performansı, ilk yanıt süresi, çözüm süresi, kök nedenler, varlıklar,
vendor sonuçları ve operasyonel etkiler incelenmiştir. Veriler gerçek bir
havalimanına veya şirkete ait değildir.

## Projenin Amacı

Çalışmanın temel amacı, ham ticket kayıtlarını karar vermeyi kolaylaştıran KPI ve
grafiklere dönüştürmektir. Dashboard aşağıdaki sorulara cevap aramaktadır:

- Ticket sayısı yıl içinde nasıl değişiyor?
- En sık hangi IT sorunları yaşanıyor?
- Hangi kategorilerde SLA gecikmesi daha fazla?
- Hangi departmanlarda çözüm süresi daha uzun?
- IT ekipleri ilk yanıt hedeflerini ne ölçüde karşılıyor?
- Kritik ticketlar hangi vardiyalarda yoğunlaşıyor?
- Terminal ve departman bazında iş yükü nasıl dağılıyor?
- Yolcu yoğunluğu veya varlık yaşı çözüm süresiyle ilişkili mi?
- Vendor sonuçları arasında belirgin fark var mı?
- IT olaylarının kullanıcı, uçuş, gecikme ve maliyet etkisi nedir?

## Veri Seti

Ana veri dosyası:

```text
data/airport_it_tickets_10000.csv
```

Veri seti 2025 yılına ait 10.000 sentetik ticket ve 53 kolondan oluşmaktadır.

### Veri Alanları

| Alan grubu | Örnek kolonlar | Kullanım amacı |
| --- | --- | --- |
| Ticket bilgileri | `ticket_id`, `status`, `priority`, `channel` | Ticket hacmi ve durum analizi |
| Tarih ve zaman | `opened_datetime`, `month`, `hour`, `shift`, `season` | Aylık, saatlik ve vardiya bazlı analiz |
| Lokasyon | `terminal_name`, `zone` | Terminal ve bölge yoğunluğu |
| Organizasyon | `department`, `department_business_criticality` | Departman iş yükü ve çözüm süresi |
| Sorun sınıflandırması | `category`, `subcategory`, `root_cause` | Sorun türü ve kök neden analizi |
| SLA ve yanıt | `sla_target_hours`, `sla_status`, `first_response_minutes` | SLA ve ilk yanıt performansı |
| Varlık bilgileri | `asset_id`, `asset_type`, `asset_age_months`, `warranty_status` | Varlık yaşı ve güvenilirlik analizi |
| Ekip ve vendor | `assigned_team`, `vendor`, `escalated`, `escalation_level` | Ekip, vendor ve eskalasyon analizi |
| Operasyonel etki | `impacted_users`, `flights_affected`, `passenger_delay_minutes` | Olayların operasyon üzerindeki etkisi |
| Finansal ve memnuniyet | `cost_estimate_eur`, `customer_satisfaction` | Tahmini maliyet ve memnuniyet analizi |
| Günlük operasyon | `passenger_volume_day`, `flight_count_day` | Yolcu ve uçuş yoğunluğu ilişkisi |

`data` klasöründe terminal, departman, kategori, varlık, ekip ve SLA politikaları
için yardımcı boyut tabloları da bulunmaktadır.

## Veri Hazırlama ve Kontroller

Pandas ile yapılan temel işlemler:

- Tarih kolonlarının uygun veri tipine dönüştürülmesi
- Sayısal ve kategorik alanların kontrol edilmesi
- Benzersiz ticket numaralarının doğrulanması
- Kapalı ticketlarda kapanış tarihi ve çözüm süresi kontrolü
- SLA sonucunun hedef süre ve çözüm süresiyle karşılaştırılması
- İlk yanıt sonucunun hedef süreyle karşılaştırılması
- Eskalasyon durumu ile eskalasyon seviyesinin tutarlılık kontrolü
- Negatif olmaması gereken operasyonel değerlerin kontrol edilmesi

Dashboard filtreleri değiştiğinde KPI değerleri sabit bir özet tablodan alınmaz;
filtrelenmiş ana veri üzerinden yeniden hesaplanır.

## Kullanılan KPI'lar

| KPI | Hesaplama |
| --- | --- |
| Toplam Ticket | Filtrelenmiş kayıt sayısı |
| Aktif Ticket | `status != "Closed"` olan kayıtlar |
| SLA Başarı Oranı | Kapalı ticketlarda `Met / (Met + Breached)` |
| Ortalama Çözüm Süresi | Kapalı ticketların ortalama `resolution_hours` değeri |
| İlk Yanıt Başarı Oranı | `first_response_met == "Yes"` olan kayıtların oranı |
| Kritik Ticket | `priority == "Critical"` olan kayıtlar |
| Eskalasyon Oranı | `escalated == "Yes"` olan kayıtların oranı |
| Yeniden Açılan Ticket | `reopened_count > 0` olan kayıtlar |
| Müşteri Memnuniyeti | Kapalı ticketların ortalama memnuniyet puanı |
| Operasyonel Etki | Etkilenen kullanıcı, uçuş, gecikme ve maliyet toplamları |

## Dashboard Sayfaları

### 1. IT Operations Overview

Bu sayfa genel operasyon durumunu gösterir:

- Toplam, aktif ve kritik ticket sayıları
- SLA ve ilk yanıt başarı oranları
- Ortalama çözüm süresi
- Aylık ticket trendi
- Kategori ve ticket durum dağılımı
- Vardiya bazında kritik ticketlar

### 2. SLA & Service

Bu sayfa hizmet performansına odaklanır:

- Kategori bazında SLA gecikmeleri
- Departman bazında ortalama çözüm süresi
- IT ekiplerinin ilk yanıt sonuçları
- Kök neden dağılımı
- Eskalasyon seviyesi ve öncelik analizi
- Filtrelenmiş ticket detayları

### 3. Assets & Impact

Bu sayfa varlıkları ve operasyonel etkiyi inceler:

- Terminal ve departman iş yükü matrisi
- Yolcu yoğunluğu ile çözüm süresi karşılaştırması
- Varlık yaşı ile çözüm süresi karşılaştırması
- Garanti durumu ve vendor sonuçları
- Kategori bazında tahmini maliyet, etkilenen kullanıcı ve uçuş sayısı

Tüm sayfalarda tarih, terminal, departman, öncelik, durum, kategori, bölge,
vardiya, sezon ve vendor filtreleri kullanılabilir.

## Analiz Sonuçları

Aşağıdaki sonuçlar sentetik veri setinin tamamı kullanılarak elde edilmiştir:

- Toplam 10.000 ticketın 8.205'i kapalı, 1.795'i aktiftir.
- Genel SLA başarı oranı `%76,75`, ilk yanıt başarı oranı `%87,15` olarak
  hesaplanmıştır.
- Ortalama çözüm süresi `12,76 saat`, ortalama müşteri memnuniyeti `3,79 / 5`
  seviyesindedir.
- En yoğun ay 1.399 ticket ile Ağustos'tur. Temmuz ayında 1.364, Eylül ayında
  1.113 ticket açılmıştır. Sentetik veri içinde yaz döneminde ticket hacmi
  artmaktadır.
- En fazla ticket 1.403 kayıtla `Access Management` kategorisindedir. Bu alanı
  `Network` ve `Business Application` takip etmektedir.
- Sayı olarak en fazla SLA gecikmesi 276 kayıtla `Business Application`
  kategorisinde görülmüştür.
- SLA gecikme oranı açısından `Server / Database` `%41,33`, `Baggage Systems`
  `%39,01` ve `Security Systems` `%35,54` ile dikkat çekmektedir.
- En uzun ortalama çözüm süresi `Commercial & Retail` departmanında
  `15,60 saat` olarak hesaplanmıştır.
- 3.298 ticket ile `Terminal 2` en yüksek ticket hacmine sahip lokasyondur.
- Kapalı ticketlarda en sık görülen kök neden 1.457 kayıtla
  `Hardware failure` olmuştur.
- Vendor karşılaştırmasında en yüksek ortalama çözüm süresi `13,39 saat` ile
  `Vendor A` için hesaplanmıştır.
- Yolcu hacmi ile çözüm süresi arasındaki korelasyon `r=0,029`, varlık yaşı ile
  çözüm süresi arasındaki korelasyon ise yaklaşık `r=0,00` çıkmıştır. Bu sentetik
  veri setinde iki değişkenin çözüm süresini tek başına açıklamadığı görülmüştür.
- Çözüm süresi ile müşteri memnuniyeti arasında `r=-0,221` düzeyinde zayıf
  negatif ilişki vardır. Çözüm süresi arttıkça memnuniyetin bir miktar düşmesi
  beklenebilir; ancak bu sonuç tek başına nedensellik göstermez.

## Sonuç ve Değerlendirme

Analiz sonucunda yalnızca ticket sayısına bakmanın yeterli olmadığı görülmüştür.
Örneğin `Access Management` en yüksek ticket hacmine sahipken, SLA gecikme oranı
`Server / Database` ve `Baggage Systems` kategorilerinde daha yüksektir. Bu
nedenle iş yükü ve hizmet riski ayrı KPI'larla değerlendirilmelidir.

Sentetik sonuçlara göre Terminal 2 için destek kapasitesi, sunucu ve bagaj
sistemleri için SLA süreçleri, sık tekrarlanan erişim talepleri için ise
self-service veya otomasyon seçenekleri incelenebilir. Vendor A'nın ortalama
çözüm süresi de sözleşme ve destek süreci açısından ayrıca değerlendirilebilir.

Bu proje sayesinde veri temizleme, KPI tanımlama, filtreleme, görselleştirme ve
analiz sonuçlarını iş problemiyle ilişkilendirme konularında uygulama yaptım.
Çalışma, özellikle havacılık, ulaşım veya yoğun operasyon ortamlarında veri
analisti, iş analisti ya da raporlama rollerine hazırlanırken geliştirdiğim bir
portföy projesidir.

## Kullanılan Teknolojiler

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- CSV

## Proje Yapısı

```text
.
|-- app.py
|-- dashboard/
|   |-- __init__.py
|   |-- charts.py
|   |-- data.py
|   |-- pages.py
|   `-- ui.py
|-- data/
|   |-- airport_it_tickets_10000.csv
|   |-- daily_airport_operations.csv
|   |-- dim_assets.csv
|   |-- dim_categories.csv
|   |-- dim_departments.csv
|   |-- dim_sla_policy.csv
|   |-- dim_teams.csv
|   `-- dim_terminals.csv
|-- screenshots/
|   |-- operations-overview.png
|   |-- sla-service-analysis.png
|   `-- assets-operational-impact.png
|-- requirements.txt
`-- README.md
```

## Kurulum ve Çalıştırma

Python 3.11 veya üzeri önerilir.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Sınırlılıklar

- Veri seti tamamen sentetiktir ve gerçek bir havalimanının performansını
  temsil etmez.
- Analizler gözlemsel ilişkilere dayanır; korelasyon sonuçları nedensellik olarak
  yorumlanmamalıdır.
- Tahmini maliyet ve operasyonel etki değerleri veri üretim senaryosuna bağlıdır.
- Proje gerçek zamanlı ticket sistemi veya veritabanına bağlı değildir.

## Geliştirme Fikirleri

- Gerçek zamanlı veri tabanı bağlantısı
- Tahmine dayalı SLA gecikme modeli
- Anomali tespiti
- Kullanıcı yetkilendirmesi
- Streamlit Community Cloud veya benzeri bir ortamda yayınlama

## Lisans

Mevcut proje dokümantasyonunda MIT lisansı belirtilmektedir. Lisans koşulları için varsa repodaki LICENSE dosyasına bakın.

## Optional private deployment
Set `AIRPORT_REQUIRE_LOGIN=1` and `AIRPORT_ALLOWED_EMAILS` to comma-separated permitted addresses. Configure Streamlit OIDC `[auth]` secrets in `.streamlit/secrets.toml` (redirect_uri, cookie_secret, client_id, client_secret, server_metadata_url). Never commit credentials. The provider must supply a verified email claim; missing/unverified claims are denied. Public synthetic demo remains the default; this does not protect CSV files already published in the repo. Test login, denial and logout before deployment.
