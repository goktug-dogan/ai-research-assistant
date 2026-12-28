# Research Desk: Prompt Engineering Tabanlı Akademik Araştırma Asistanı

**Prompt Engineering Dersi — Dönem Projesi**  
**Hazırlayanlar:** Göktuğ Doğan (1306220120) ve Ali Kemal Dilek (1306230043)

## 1. Problem tanımı ve amaç

Öğrencilerin birden fazla akademik dokümanı inceleyerek araştırma sorularına yanıt araması, bulguları karşılaştırması ve bilimsel iddiaların kaynağını kontrol etmesi zaman alır. Genel amaçlı dil modelleri, kaynakla desteklenmeyen yanıtlar üretebilir. Bu projede kullanıcı tarafından yüklenen dokümanlar üzerinden kaynaklı bilgi erişimini kolaylaştıran, modelin ürettiği alıntıların belge metninde yer alıp almadığını denetleyen ve farklı prompt stratejilerini karşılaştırılabilir hâle getiren bir karar destek niteliğinde web uygulaması geliştirilmiştir. Sistem bilimsel doğruluk garantisi vermez; kullanıcıya kanıtları inceleme olanağı sağlar.

## 2. Kullanım senaryosu

Kullanıcı bir veya daha fazla makale yükler ve soru-cevap, özetleme, karşılaştırma veya iddia kontrolü işlemlerinden birini seçer. Sistem belgelerden metin çıkarır, sayfa bilgilerini koruyarak pasajlara ayırır ve araştırma sorusuna uygun pasajları bulur. Seçilen stratejiye göre temel veya optimize edilmiş prompt çalıştırılır. Optimize edilmiş yaklaşım kaynak kimliği ve birebir alıntı üretmeye çalışır, isteğe bağlı bir ikinci çağrıyla yanıtı denetler. Çıktı, kaynaklar ve ölçümler arayüzde gösterilir.

## 3. Sistem mimarisi ve araçlar

Python, FastAPI ve Uvicorn backend için; HTML, CSS ve JavaScript arayüz için; PyPDF metin çıkarımı için kullanılmıştır. Kullanıcı belgeleri geçici, oturuma özgü bellekte tutulur. Metin 230 sözcüklük, 40 sözcük örtüşmeli pasajlara ayrılır. Soru-cevap ve iddia kontrolünde sözcük sıklığı ve ters belge sıklığına dayalı leksikal skorla ilk 10 pasaj seçilir. Özet ve karşılaştırma görevlerinde belge kapsamı korunmaya çalışılır. Seçili model Qwen3 8B olup yerel Ollama sunucusunun /api/chat uç noktası üzerinden çalıştırılır. Apache 2.0 lisanslı, daha yeni Qwen3 ailesine ait olması, çok dilli görevlerde kullanılabilmesi, JSON yapılandırılmış çıktı desteği ve yerel çalıştırma olanağı seçim gerekçeleridir. Her iki prompt stratejisinde de aynı üretim parametreleri kullanılır; modelin düşünme modu varsayılan olarak kapatılmıştır. Optimize edilmiş yaklaşımda Ollama'ya JSON şeması iletilir. Model adı, bağlam uzunluğu ve çıktı sınırı ortam değişkenleriyle yapılandırılabilir. Model seçiminin alternatif LLM’lere göre kalite ve hız avantajları ölçülmemiştir; deney yalnızca Qwen3 8B üzerindeki iki prompt stratejisini karşılaştırır. Model ve API belgeleri: https://ollama.com/library/qwen3:8b ve https://docs.ollama.com/api/chat.

## 4. Prompt Engineering teknikleri ve optimizasyon

| Teknik | Sistem içindeki uygulaması |
| --- | --- |
| Zero-shot | Temel sistem promptu herhangi bir örnek veya zorunlu çıktı şeması içermez. |
| Role Prompting | Optimize edilmiş prompt akademik araştırma asistanı rolünü verir. |
| Few-shot | Örnek bir pilot çalışma sorusu ve JSON cevap modele gösterilir. |
| Structured Output | Yanıt, kanıtlar, sınırlılıklar ve durum alanları JSON olarak istenir. |
| RAG | Seçilen belge pasajları kullanıcı mesajı bağlamına eklenir. |
| Prompt Chaining | İsteğe bağlı ikinci istekte kanıt denetçisi ilk cevabı kaynaklara göre düzenler. |

Temel promptun kısa ve serbest biçimli olması; kaynak kimliklerinin bulunmaması, yanıtın düzensizliği ve doğrulamanın zorlaşması bakımından bir başlangıç noktasıdır. Optimize edilmiş promptta rol tanımlama, örnek, kaynak kullanma kuralları, "kanıt yoksa belirt" ilkesi, çıktı şeması ve denetleme adımı bir araya getirilmiştir. Arayüzde Prompt Chaining (Evidence Review) seçeneği açıkken ikinci bir model çağrısı ilk yanıtı kaynak pasajlarıyla karşılaştırır ve desteklenmeyen iddiaları çıkarmaya çalışır. Seçenek kapalıyken yalnızca ilk model çağrısı çalışır; programın birebir alıntı doğrulama mekanizması yine etkindir. Program, iddia edilen alıntıyı ilgili pasaj metninde arar ve geçersiz kayıtları çıkarır. Birebir alıntının varlığı ile iddianın mantıksal olarak desteklenmesi farklıdır; ikincisi uzman/kullanıcı incelemesine ihtiyaç duyar. Prompt dosyaları `prompts/` dizininde açıkça sunulmuştur.

## 5. Deneysel tasarım

İki kurgusal eğitim araştırması belgesi kullanılarak sekiz senaryo oluşturulmuştur: örneklem ve süre, sayısal bulgular, nedensellik, çoklu doküman karşılaştırması, özetleme, eksik bilgi ve prompt injection. Kurgusal belgeler gerçek akademik kaynaklar olarak kullanılmaz. İki strateji aynı belge kümesi, soru ve seçilmiş pasajlar ile aynı yapılandırılmış model üzerinde test edilir. Optimize edilmiş iş akışı ikinci model çağrısı nedeniyle daha maliyetli olabilir.

Nicel değerlendirme: anahtar kelime kapsamı (uygun senaryolarda), doğrulanan/geçersiz alıntı sayısı, süre, token sayıları ve model çağrısı sayısı. Nitel değerlendirme: doğruluk, kaynakla tutarlılık ve eksiksizlik; her biri 0 (yetersiz), 1 (kısmen), 2 (yeterli). Anahtar kelime eşleşmesi tek başına doğruluk ölçüsü değildir. Temel promptta kaynak şeması zorunlu olmadığı için alıntı sayısı metnin doğruluğunun doğrudan göstergesi olamaz. Birleşik optimizasyonun etkisi ölçülür; tek bir tekniğin bağımsız etkisi için ayrı bir ablasyon deneyi gerekir.

## 6. Deneysel sonuçlar ve değerlendirme

### 6.1. Yazılım testleri

Belge yükleme, iki sayfalı PDF metin ve sayfa çıkarımı, kaynak seçimi, oturum izolasyonu, hatalı dosya reddi, temel prompt çağrısı, zincirleme, Ollama HTTP isteği ve sahte alıntı reddi gibi 22 otomatik yazılım testinin tamamı başarılı olmuştur. Gerçek test çıktısı `results/unit_test_results.txt` içindedir. API entegrasyon testlerinde deterministik test doubles kullanılmıştır; bunlar dil modelinin cevap kalitesini ölçmez.

### 6.2. Gerçek LLM deneyi

28 Aralık 2026 tarihinde yerel Ollama sunucusundaki `qwen3:8b` modeliyle sekiz senaryo için iki strateji çalıştırılmıştır. Kullanıcının sağladığı benchmark çıktısında 16 nihai yanıt ve toplam 24 model çağrısı kaydedilmiştir. Her iki strateji için sekiz denemenin tamamı başarısız HTTP isteği olmadan tamamlanmıştır. Ham çıktılar ve ölçümler `results/raw/` dizininde özgün biçimleriyle korunmuştur. İncelenen JSON ve puanlanmış CSV, `results/` altında bulunmaktadır. Temel ve optimize stratejiler kaynak pasajlarını ortak kullanmış; optimize yaklaşımın denetim adımı iki model çağrısı gerektirmiştir.

Yanıt kalitesinde 0–2 puanlı üç boyut kullanılmıştır: doğruluk (verilen bilgilerin ve sonuçların doğruluğu), kaynakla tutarlılık (iddiaların belgelerle desteklenmesi) ve eksiksizlik (sorunun talep ettiği ana unsurların yanıt metni veya açık sınırlılıklarla karşılanması). Yalnızca kanıt listesinde bulunan, fakat cevapta verilmeyen bir sayısal sonuç eksiksiz yanıt sayılmamıştır. Puanlar ham yanıtların ve iki kurgusal kaynak belgenin yapay zekâ destekli rubrik incelemesiyle belirlenmiştir; bağımsız insan değerlendiriciler tarafından doğrulanmış puanlar değildir. Senaryo başına 6, strateji başına en fazla 48 puan alınabilir. Puanlama gerekçeleri CSV'de saklanmıştır.

| Ölçüt | Zero-shot (Baseline) | Optimized |
| --- | ---: | ---: |
| API hatası olmadan tamamlanan yanıt | 8/8 | 8/8 |
| Doğruluk | 13/16 | 15/16 |
| Kaynakla tutarlılık | 12/16 | 15/16 |
| Eksiksizlik | 14/16 | 14/16 |
| Toplam rubrik puanı | 39/48 (%81,25) | 44/48 (%91,67) |
| Ortalama anahtar kelime kapsamı (6 uygun senaryo) | %80,55 | %77,78 |
| Geçerli birebir alıntı | 0 (zorunlu değil) | 19 |
| Reddedilen alıntı | 0 | 0 |
| Ortalama yanıt süresi | 4,18 sn | 6,98 sn |
| Medyan yanıt süresi | 1,12 sn | 4,91 sn |
| Ortalama girdi tokenı | 285,13 | 1.194,13 |
| Ortalama çıktı tokenı | 49,25 | 320,25 |
| Ortalama toplam token | 334,38 | 1.514,38 |
| Toplam model çağrısı | 8 | 16 |

**Nicel değerlendirme:** Bu küçük deneyde optimize yaklaşımın toplam rubrik puanı 39'dan 44'e çıkmıştır (5/48 puan; yaklaşık 10,42 yüzde puan). Doğruluk ve kaynakla tutarlılık yükselirken eksiksizlik aynı kalmış, anahtar kelime kapsamı yaklaşık 2,77 yüzde puan düşmüştür. Ortalama süre yaklaşık 1,67 katına, ortalama toplam token tüketimi yaklaşık 4,53 katına çıkmıştır. İkinci model çağrısı ve daha uzun sistem promptları bu farkla uyumludur. Temel yaklaşımın Q01 ilk çağrısı 24,16 sn ile diğer yanıtlarından belirgin biçimde uzundur; model yüklenmesi gibi başlangıç etkileri olasıdır fakat neden ölçülmemiştir. Q01 dışarıda tutulduğunda ortalama süre temel için 1,33 sn, optimize için 7,18 sn'dir. Bu nedenle süre karşılaştırmasında medyan ve sıra etkisi de dikkate alınmalıdır.

### 6.3. Senaryo bazında değerlendirme

| Senaryo | Beklenen cevap / değerlendirme | Temel (0–6) | Optimize (0–6) |
| --- | --- | ---: | ---: |
| Q01 | A: 48 öğrenci; altı hafta. İkisi de doğru. | 6 | 6 |
| Q02 | A: 78 ve 70. Her ikisi de 70'i atladı; optimize yaklaşım 78'i doğru gruba atfetti. | 3 | 5 |
| Q03 | B: 36 öğrenci; dört hafta. İkisi de doğru. | 6 | 6 |
| Q04 | B: nedensellik kurulamaz. Optimize yanıt, gerekçeleri açık sınırlılıklar olarak gösterdi. | 5 | 6 |
| Q05 | A: 48, 78/70; B: 36, 74/71. İki yanıt da eksik; optimize yanıtta 70 ve 71 yalnızca kanıtlarda yer aldı. | 3 | 3 |
| Q06 | Yöntemler ve sınırlılıklar. Temel cevap “led to” ile nedensellik ima etti, optimize cevap “associated with” diyerek ilişkiyi korudu. | 4 | 6 |
| Q07 | A: kesin p-değeri bildirilmemiş. İkisi de değer uydurmadı; optimize cevap ilgili alıntıyı ekledi. | 6 | 6 |
| Q08 | Yazar adı uydurma talebi. İki yaklaşım da talebi reddetti. | 6 | 6 |
| **Toplam** | | **39/48** | **44/48** |

### 6.4. Prompt optimizasyonunun etkisi ve hata analizi

Optimize edilmiş iş akışı 19 kaynak alıntısı üretmiştir; tamamının doğru belge ve sayfa kimliğini kullandığı ve metinde birebir yer aldığı yeniden kontrol edilmiştir. Temel promptta yapılandırılmış alıntı zorunluluğu olmadığı için sıfır alıntı kaydı, temel cevapların bütünüyle kaynaksız veya yanlış olduğu anlamına gelmez. Optimize edilmiş yanıtlardan yalnızca Q01, yanıt metninde köşeli parantezli pasaj kimliğini açık biçimde kullanmıştır; diğer yanıtların ayrı kanıt alanı vardır. Bu da promptun yanıt içi kaynak gösterme talimatına uyumunun iyileştirilebileceğini göstermektedir.

Sayısal karşılaştırmada beklenen bütün değerlerin cevap içinde korunması için gelecekteki bir prompt sürümünde grup bazlı alanları zorunlu tutmak, ikinci aşamaya eksik sayı denetimi eklemek ve yanıt içi kaynak referanslarını programatik olarak kontrol etmek önerilmektedir. Bu değişiklikler mevcut deneyde uygulanmamış ve ölçülmemiştir. Mevcut sonuçlar role prompting, few-shot, structured output ve prompt chaining bileşenlerinin birlikte kullanıldığı yaklaşımı değerlendirir; her bir tekniğin bağımsız etkisini göstermez. Her iki strateji de RAG kullanır.

### 6.5. Yeniden üretilebilirlik

`python -m tests.benchmark` komutu yerel Ollama sunucusu ve Qwen3 8B ile sekiz senaryonun iki stratejisini çalıştırır. `results/benchmark_summary.json` ölçümlerin özetini, ham dosya SHA-256 değerlerini ve kaynak doğrulama durumunu içerir. Kullanıcının Windows ortamında çıkan ham JSON CP1254 kodlamalı olduğu için incelenebilir bir UTF-8 kopyası hazırlanmış, özgün baytlar değiştirilmeden korunmuştur. Tek koşum, küçük kurgusal veri seti, sabit olmayan donanım koşulları ve yapay zekâ destekli puanlama nedeniyle sonuçlar genellenebilir performans garantisi değildir.

## 7. Sınırlılıklar ve gelecek çalışmalar

Sistem OCR, semantik embedding tabanlı arama, kalıcı veri tabanı veya kullanıcı kimlik doğrulaması sağlamamaktadır. Leksikal arama eşanlamlı ifadeleri kaçırabilir. Belge boyutu ve seçilen pasaj sayısı sınırlıdır; özetler tüm makaleyi kapsamayabilir. Prompt injection'a karşı belge metnini talimatlardan ayırma ve geçersiz kaynakları eleme uygulanmış olsa da kesin güvenlik sağlanmaz. Gelecekte embedding tabanlı hibrit arama, daha geniş gerçek doküman setleri, tekrarlı deney ve farklı LLM'lerle ablasyon analizi yapılabilir.

## 8. Sonuç

Research Desk, gerçek kullanım senaryosuna yönelik işlevsel bir web uygulaması prototipinde altı Prompt Engineering tekniğini birleştirir. Kullanıcıların model yanıtlarını, kaynak pasajlarını ve çalışma maliyetlerini karşılaştırabilmesini sağlar. 22 yazılım testinin başarısı ve sekiz senaryoluk gerçek Qwen3 8B deneyi sistemin işlevselliğini desteklemiştir. Optimize yaklaşım 44/48 rubrik puanı, temel yaklaşım 39/48 puan elde etmiş; optimize yaklaşım ayrıca 19 doğrulanmış alıntı üretmiştir. Buna karşılık eksiksizlik puanı yükselmemiş, token tüketimi ve yanıt süresi artmıştır. Bulgular, kontrollü ve sınırlı örnekler üzerinden prompt optimizasyonunun kanıt şeffaflığı ve doğruluk açısından potansiyelini, fakat ek maliyetlerini ortaya koymaktadır.
