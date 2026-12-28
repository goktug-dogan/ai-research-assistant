# Research Desk: Prompt Engineering Tabanlı Akademik Araştırma Asistanı

**Prompt Engineering Dersi — Dönem Projesi**  
**Hazırlayanlar:** Göktuğ Doğan (1306220120) ve Ali Kemal Dilek (1306230043)

## 1. Problem tanımı ve amaç

Öğrencilerin birden fazla akademik dokümanı inceleyerek araştırma sorularına yanıt araması, bulguları karşılaştırması ve bilimsel iddiaların kaynağını kontrol etmesi zaman alır. Genel amaçlı dil modelleri, kaynakla desteklenmeyen yanıtlar üretebilir. Bu projede kullanıcı tarafından yüklenen dokümanlar üzerinden kaynaklı bilgi erişimini kolaylaştıran, modelin ürettiği alıntıların belge metninde yer alıp almadığını denetleyen ve farklı prompt stratejilerini karşılaştırılabilir hâle getiren bir karar destek niteliğinde web uygulaması geliştirilmiştir. Sistem bilimsel doğruluk garantisi vermez; kullanıcıya kanıtları inceleme olanağı sağlar.

## 2. Kullanım senaryosu

Kullanıcı bir veya daha fazla makale yükler ve soru-cevap, özetleme, karşılaştırma veya iddia kontrolü işlemlerinden birini seçer. Sistem belgelerden metin çıkarır, sayfa bilgilerini koruyarak pasajlara ayırır ve araştırma sorusuna uygun pasajları bulur. Seçilen stratejiye göre temel veya optimize edilmiş prompt çalıştırılır. Optimize edilmiş yaklaşım kaynak kimliği ve birebir alıntı üretmeye çalışır, isteğe bağlı bir ikinci çağrıyla yanıtı denetler. Çıktı, kaynaklar ve ölçümler arayüzde gösterilir.

## 3. Sistem mimarisi ve araçlar

Python, FastAPI ve Uvicorn backend için; HTML, CSS ve JavaScript arayüz için; PyPDF metin çıkarımı için kullanılmıştır. Kullanıcı belgeleri geçici, oturuma özgü bellekte tutulur. Metin 230 sözcüklük, 40 sözcük örtüşmeli pasajlara ayrılır. Soru-cevap ve iddia kontrolünde sözcük sıklığı ve ters belge sıklığına dayalı leksikal skorla ilk 10 pasaj seçilir. Özet ve karşılaştırma görevlerinde belge kapsamı korunmaya çalışılır. Seçili model Qwen3 8B olup yerel Ollama sunucusunun /api/chat uç noktası üzerinden çalıştırılır. Apache 2.0 lisanslı, daha yeni Qwen3 ailesine ait olması, çok dilli görevlerde kullanılabilmesi, JSON yapılandırılmış çıktı desteği ve yerel çalıştırma olanağı seçim gerekçeleridir. Her iki prompt stratejisinde de aynı üretim parametreleri kullanılır; modelin düşünme modu varsayılan olarak kapatılmıştır. Optimize edilmiş yaklaşımda Ollama'ya JSON şeması iletilir. Model adı, bağlam uzunluğu ve çıktı sınırı ortam değişkenleriyle yapılandırılabilir. Model seçiminin kalite ve hız açısından avantajları henüz deney sonuçlarıyla doğrulanmış değildir. Model ve API belgeleri: https://ollama.com/library/qwen3:8b ve https://docs.ollama.com/api/chat.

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

## 6. Test sonuçları ve mevcut durum

Yazılım testleri belge yükleme, iki sayfalı PDF metin ve sayfa çıkarımı, kaynak seçimi, oturum izolasyonu, hatalı dosya reddi, temel prompt çağrısı, zincirleme ve sahte alıntı reddini kapsar. Gerçek test çıktısı `results/unit_test_results.txt` içindedir. API entegrasyon testlerinde yapay test doubles kullanılmıştır; bunlar gerçek dil modeli yanıtları değildir.

Canlı deneye ait şu an ölçüm yoktur çünkü bu geliştirme ortamından kullanıcının bilgisayarındaki yerel Ollama sunucusuna ulaşılamamaktadır. `python -m tests.benchmark` komutu canlı yapılandırma ile çalıştırıldığında sekiz senaryonun iki stratejisi için ham yanıtları ve puanlama CSV'sini üretir. İnsan tarafından verilecek puanlar modele ait gerçek çıktılar incelenerek doldurulmalıdır. Demo modu alıntı seçen deterministik bir arayüz gösterimidir, üretken yapay zekâ performansı olarak raporlanamaz. Teslimden önce canlı benchmark çalıştırılıp gerçek sonuçlar rapora eklenmelidir.

## 7. Sınırlılıklar ve gelecek çalışmalar

Sistem OCR, semantik embedding tabanlı arama, kalıcı veri tabanı veya kullanıcı kimlik doğrulaması sağlamamaktadır. Leksikal arama eşanlamlı ifadeleri kaçırabilir. Belge boyutu ve seçilen pasaj sayısı sınırlıdır; özetler tüm makaleyi kapsamayabilir. Prompt injection'a karşı belge metnini talimatlardan ayırma ve geçersiz kaynakları eleme uygulanmış olsa da kesin güvenlik sağlanmaz. Gelecekte embedding tabanlı hibrit arama, daha geniş gerçek doküman setleri, tekrarlı deney ve farklı LLM'lerle ablasyon analizi yapılabilir.

## 8. Sonuç

Research Desk, gerçek kullanım senaryosuna yönelik işlevsel bir web uygulaması prototipinde altı Prompt Engineering tekniğini birleştirir. Kullanıcıların model yanıtlarını, kaynak pasajlarını ve çalışma maliyetlerini karşılaştırabilmesini sağlar. Doğrulanmış yazılım testleri sistem bileşenlerinin çalışmasını destekler; model başarısına ilişkin karşılaştırmalı çıkarımlar ise canlı deney tamamlandıktan sonra yapılmalıdır.
