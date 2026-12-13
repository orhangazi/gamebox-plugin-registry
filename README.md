# GameBOX Plugin Registry

GameBOX için sürüm kataloğu [catalog.json](catalog.json) dosyasıdır. Şu anda özel depodur. Bu katalog veya paketler anonim olarak indirilemez. Uygulamaya kişisel GitHub anahtarı eklemeyin.

## Yeni eklenti ve güncelleme

1. [SDK](https://github.com/orhangazi/gamebox-plugin-sdk) ile manifesti doğrulayın. ZIP paketini kendi deponuzda GitHub Releases üzerinde `v1.2.3` biçiminde etiketleyerek yayımlayın.
2. ZIP için boyutu ve SHA-256 değerini kaydedin. Aynı sürümde paket değiştirmeyin.
3. Katalogda eklenti kimliğiniz için tek bir kayıt oluşturun veya mevcut kaydı yeni sürüme taşıyın. Topluluk eklentileri `community` kanalını kullanır. `gamebox.*` adları resmî eklentilere ayrılmıştır.
4. Python 3.11+ ile `python validate.py`, `python -m unittest` ve yerel ZIP için `python validate.py path/to/package.zip` çalıştırın.
5. Kaynak kodu ve sürüm bağlantısı ile birlikte bir pull request açın. Özel depo için erişim gerekir.

CI, aday paketleri çalıştırmadan katalog biçimini denetler. İncelemede kaynak kodu, yayıncı, lisanslar, indirme adresi ve gerçek paketin özeti kontrol edilmelidir. SHA-256 tek başına yayıncı kimliğini kanıtlamaz. Katalog kaydı çalıştırma izni vermez.
