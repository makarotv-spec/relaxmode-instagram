# Relax Mode – Instagram Otomatik Paylaşım Botu: Kurulum Rehberi

Bu sistem her gün belirlediğiniz saatte kendiliğinden çalışır:

1. Ticimax'in Facebook ürün XML'ini okur.
2. Stokta olan ve daha önce paylaşılmamış bir ürün seçer. İndirimdeki ürünlere öncelik verir. Aynı ürünün beden ve renk varyasyonlarını tek ürün sayar.
3. Ürün görselini, adını, fiyatını (indirim varsa yüzdesiyle), kısa açıklamasını ve hashtag'leri Instagram'a post olarak atar. İsterseniz aynı görseli story olarak da paylaşır.
4. Paylaştığı ürünleri `posted.json` dosyasına kaydeder. Bütün ürünler bitince başa döner.

**Maliyeti yoktur.** Program GitHub Actions'ta (ücretsiz kota) çalışır, Instagram'a Meta'nın ücretsiz API'siyle paylaşım yapar. Bilgisayarınızın açık olması gerekmez.

Kurulum bir kez yapılır ve yaklaşık 45–60 dakika sürer. Toplam 4 bölüm var.

---

## Bölüm 1 – Meta'dan gerekli iki bilgiyi alın

İhtiyacınız olanlar: **ACCESS_TOKEN** (Instagram'a paylaşım izni veren anahtar) ve **IG_USER_ID** (Instagram işletme hesabınızın kimliği).

### 1.1 Meta geliştirici uygulaması oluşturun (ücretsiz)

1. **developers.facebook.com** adresine Facebook hesabınızla giriş yapın. İlk kez giriyorsanız "Geliştirici olarak kaydol" adımlarını tamamlayın.
2. **Uygulamalarım → Uygulama oluştur** yolunu izleyin.
3. Uygulama adı olarak örneğin `Relax Mode Paylasim` yazın.
4. Kullanım alanı (use case) sorulduğunda **Instagram'daki içerikleri yönetmeyle** ilgili seçeneği seçin. Tür sorulursa **İşletme (Business)** seçin.
5. İşletme portföyü olarak **Relax Tunto**'yu seçin ve uygulamayı oluşturun.

> Uygulama "Geliştirme modunda" kalabilir. Sadece kendi hesabınıza paylaşım yapacağınız için Meta incelemesine göndermeniz **gerekmez**.

### 1.2 Kısa süreli erişim anahtarı (token) alın

1. **developers.facebook.com/tools/explorer** adresini açın (Graph API Gezgini).
2. Sağ tarafta **Meta Uygulaması** olarak az önce oluşturduğunuz uygulamayı seçin.
3. **Kullanıcı veya Sayfa** kısmında "Kullanıcı Erişim Anahtarı" seçili olsun.
4. **İzinler** bölümüne şunları ekleyin:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_show_list`
   - `pages_read_engagement`
   - `business_management`
5. **Generate Access Token / Erişim Anahtarı Oluştur** butonuna basın. Açılan pencerede Relax Mode Facebook sayfasını ve Instagram hesabını seçip izin verin.

### 1.3 Anahtarı uzun süreli yapın

1. Oluşan anahtarın yanındaki **ⓘ** simgesine, ardından **"Erişim Anahtarı Aracında Aç"** seçeneğine tıklayın. Ya da doğrudan **developers.facebook.com/tools/debug/accesstoken** adresine gidip anahtarı yapıştırın.
2. Sayfanın altındaki **"Erişim Anahtarını Uzat" (Extend Access Token)** butonuna basın.
3. Çıkan **uzun süreli** anahtarı kopyalayın.

### 1.4 Süresiz sayfa anahtarını ve Instagram kimliğini alın

1. Graph API Gezgini'ne dönün ve anahtar kutusuna **uzun süreli anahtarı** yapıştırın.
2. Sorgu kutusuna şunu yazıp **Gönder**'e basın:

   ```
   me/accounts?fields=name,access_token,instagram_business_account
   ```

3. Sonuçta Relax Mode sayfanızı bulun. Oradan iki değeri not alın:
   - `access_token` → bu sizin **ACCESS_TOKEN** değeriniz. Uzun süreli kullanıcı anahtarından üretilen bu sayfa anahtarının süresi dolmaz.
   - `instagram_business_account` → `id` → bu sizin **IG_USER_ID** değeriniz.

> ⚠️ ACCESS_TOKEN bir şifre gibidir. Kimseyle paylaşmayın, e-postaya ya da mesaja yapıştırmayın. Sadece Bölüm 3'te GitHub'ın gizli alanına girin.
> Facebook şifrenizi değiştirirseniz ya da uygulamanın iznini kaldırırsanız anahtar geçersiz olur. O zaman 1.2–1.4 adımlarını tekrarlayıp yeni anahtarı GitHub'a girmeniz yeterli.

---

## Bölüm 2 – GitHub'a programı yükleyin

1. **github.com** adresinde ücretsiz bir hesap açın.
2. Sağ üstteki **+ → New repository** seçeneğine tıklayın.
   - Repository name: `relaxmode-instagram`
   - Görünürlük olarak **Private (Gizli)** seçin.
   - **Create repository** butonuna basın.
3. Açılan sayfada **"uploading an existing file"** linkine tıklayın.
4. Size gönderilen ZIP dosyasını bilgisayarınızda açın. İçindeki **her şeyi**, `.github` klasörü dahil, tarayıcı penceresine sürükleyip bırakın. Yüklenmesi gerekenler:
   - `bot.py`
   - `posted.json`
   - `KURULUM.md`
   - `.github/workflows/instagram.yml`
5. Alttaki **Commit changes** butonuna basın.

> `.github` klasörü Windows'ta gizli görünebilir. Dosya Gezgini'nde **Görünüm → Gizli öğeler** seçeneğini açın. Yükledikten sonra repoda `.github/workflows/instagram.yml` dosyasının göründüğünü kontrol edin.

---

## Bölüm 3 – Gizli bilgileri ve ayarları girin

Reponuzda **Settings → Secrets and variables → Actions** yolunu izleyin.

### 3.1 Secrets sekmesi (gizli bilgiler)

Her biri için **New repository secret** butonuna basıp ekleyin:

| Ad (Name) | Değer (Secret) |
|---|---|
| `FEED_URL` | Ticimax Facebook ürün XML linkiniz (Meta kataloğuna eklediğiniz link) |
| `IG_USER_ID` | Bölüm 1.4'te aldığınız Instagram kimliği |
| `ACCESS_TOKEN` | Bölüm 1.4'te aldığınız sayfa anahtarı |

### 3.2 Variables sekmesi (ayarlar, hepsi isteğe bağlı)

| Ad (Name) | Örnek değer | Açıklama |
|---|---|---|
| `HASHTAGS` | `#relaxmode #yenisezon #indirim` | Açıklamanın sonuna eklenecek etiketler |
| `CTA_TEXT` | `Satın almak için profildeki linke tıklayın 👆` | Çağrı cümlesi |
| `POSTS_PER_RUN` | `1` | Her çalışmada kaç ürün paylaşılsın |
| `POST_STORY` | `1` | `1` yazarsanız aynı görsel story olarak da paylaşılır (linksiz) |
| `SHOW_DISCOUNT` | `0` | `0` yazarsanız "%70 indirim: … yerine …" yerine sadece satış fiyatı yazılır |
| `INCLUDE_DESC` | `1` | `1` yazarsanız ürün açıklamasının ilk kısmı da posta eklenir (varsayılan: eklenmez) |
| `IMAGE_FIX` | `0` | `0` yazarsanız uygun olmayan görseller düzeltilmez, o ürün atlanır |

---

## Bölüm 4 – Test edin ve açın

1. Reponuzda üstteki **Actions** sekmesine tıklayın. Bir uyarı çıkarsa **"I understand my workflows, go ahead and enable them"** butonuna basın.
2. Soldan **"Instagram otomatik paylasim"** iş akışını seçin.
3. Sağdaki **Run workflow** butonuna basın. Kutuda **`1`** (test modu) yazılı kalsın, sonra yeşil **Run workflow** butonuna basın.
4. Çalışma birkaç saniye içinde listede belirir. Tıklayıp **"Urun sec ve paylas"** adımını açın. Seçilen ürünü ve hazırlanan açıklamayı orada görürsünüz. Test modunda paylaşım **yapılmaz**.
5. Her şey doğru görünüyorsa tekrar **Run workflow** butonuna basın, bu kez kutuya **`0`** yazın. Birkaç saniye içinde ilk post Instagram'da yayınlanır. 🎉

Bundan sonra sistem **her gün Türkiye saatiyle 20:00'de** kendiliğinden çalışır. Sizin yapmanız gereken bir şey yok.

---

## Sık sorulanlar

**Paylaşım saatini nasıl değiştiririm?**
`.github/workflows/instagram.yml` dosyasını GitHub'da açın, kalem simgesine tıklayın ve `cron: "0 17 * * *"` satırını değiştirin. Saat **UTC** cinsindendir, Türkiye saatinden 3 saat geridir. Örnekler:
- Her gün 12:00 → `"0 9 * * *"`
- Günde iki kez, 12:00 ve 20:00 → `"0 9,17 * * *"`
GitHub zamanlanmış işleri bazen birkaç dakika geç başlatır, bu normaldir.

**"Görsel uygun değil … 4:5 formatına çevrildi" yazıyor.**
Instagram postlarında görselin en/boy oranının 4:5 (dikey) ile 1.91:1 (yatay) arasında olması ve görselin JPEG olması gerekir. Moda fotoğrafları genelde daha uzun dikeydir (örneğin 2:3). Program önce ürünün ek görsellerini dener. Hiçbiri uymazsa ana görseli, ücretsiz ve hesap gerektirmeyen **wsrv.nl** görsel servisiyle 1080×1350 (4:5) boyutuna getirir. Bunu yaparken kenarlara beyaz boşluk ekler, ürün kırpılmaz. Bu servise ulaşılamazsa o ürün atlanır ve ertesi gün başka bir ürün denenir.

**Bir ürünün tekrar paylaşılmasını ya da hiç paylaşılmamasını nasıl sağlarım?**
`posted.json` dosyasında `posted` listesi paylaşılan ürün kodlarını tutar. Bir kodu listeden silerseniz o ürün tekrar paylaşılabilir. Bir ürünün hiç paylaşılmamasını istiyorsanız kodunu `skipped` bölümüne `"5076": "manuel"` şeklinde ekleyin.

**Sistemi durdurmak istersem?**
**Actions** sekmesinde iş akışını seçin, sağ üstteki **⋯** menüsünden **Disable workflow** deyin.

**Story'ye link ekleniyor mu?**
Hayır. Instagram, link etiketinin otomatik eklenmesine izin vermiyor. Story'ler linksiz "yeni ürün" duyurusu olarak paylaşılır. Post açıklamasındaki linkler de Instagram'da tıklanmadığı için açıklamada "profildeki linke tıklayın" yönlendirmesi kullanılır. Profil (bio) linkinizi sitenize ya da "Yeni Ürünler" sayfanıza yönlendirin.
