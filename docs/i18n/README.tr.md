# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · Türkçe · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> Yüksek performanslı bir C++20 olay döngüsü çerçevesi — iş parçacığı güvenli mesajlar, zamanlayıcılar, promise'ler ve coroutine'ler tek bir modern kütüphanede.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework, asenkron görevleri verimli ve güvenli bir şekilde yönetmek için tasarlanmış modern bir olay döngüsü çerçevesidir. Çok iş parçacıklı C++ uygulamalarında mesajları, zamanlayıcıları, promise'leri ve coroutine'leri işlemek için esnek bir mimari sunar.

## İçindekiler

- [Özellikler](#özellikler)
- [Mimari](#mimari)
- [API Genel Bakış](#api-genel-bakış)
- [Örnekler](#örnekler)
- [Derleme](#derleme)
- [Test Etme](#test-etme)
- [Performans](#performans)
- [Katkıda Bulunma](#katkıda-bulunma)
- [Lisans](#lisans)

## Özellikler

### Temel Bileşenler

| Bileşen             | Açıklama                           | Temel Özellikler                                 |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | Ana olay döngüsü koordinatörü      | İş parçacığı güvenli gönderim, coroutine entegrasyonu |
| **EventQueue**      | Yüksek performanslı olay kuyruğu   | Öncelik işleme, gecikmeli yürütme, şablonlar     |
| **TimerManager**    | Hassas zamanlayıcı yönetimi        | Tek seferlik ve periyodik zamanlayıcılar, mikrosaniye hassasiyeti |
| **Promise System**  | Modern asenkron kalıp (JS A+)      | Zincirlenebilir devamlar, hata işleme            |
| **Coroutines System** | C++20 coroutine entegrasyonu     | Doğal async/await sözdizimi, askıya alma/devam ettirme |
| **Handler Pattern** | Mesaj tabanlı iletişim            | Android tarzı mesajlaşma, esnek dağıtım          |
| **CPU Task Executor** | CPU yoğun görev izolasyonu       | Zaman aşımı koruması                             |

### Gelişmiş Özellikler

- **C++20 Coroutine Desteği**: awaitWork, awaitPost, awaitDelay ile yerel co_await entegrasyonu
- **Çift Asenkron Paradigma**: Farklı kullanım durumları için hem Promise zincirleri hem de coroutine'ler
- **Asenkron Görev Yönetimi**: future'lı fonksiyon gönderimi, gecikmeli yürütme, promise tabanlı iş akışları
- **Yüksek Hassasiyetli Zamanlayıcılar**: Mikrosaniye doğruluğu, chrono süre desteği, RAII zamanlayıcı yönetimi
- **İş Parçacığı Güvenli İşlemler**: Kilitsiz (lock-free) kuyruklar, atomik işlemler, güvenli iş parçacıkları arası iletişim
- **CPU Yoğun Görev İzolasyonu**: Yoğun işlemler için ayrı CPU yoğun görev iş parçacığı
- **Android Tarzı Mesajlaşma**: Yapılandırılmış iletişim için tanıdık Handler/Message kalıbı
- **Modern C++ Tasarımı**: C++20 özellikleri, RAII ilkeleri, akıllı işaretçi yönetimi

## Mimari

### Sistem Genel Bakış

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### Coroutine'li İş Parçacığı Modeli

```
Ana İş Parçacığı          Olay Döngüsü İş Parçacığı   CPU Yoğun Görev İş Parçacığı
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ görevleri işle            │
     │ co_await awaitWork()     │ yetkilendir               │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (coroutine askıda)       │                           │ yürüt
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ coroutine'i devam ettir   │
     │ (coroutine devam etti)   │                           │
```

## API Genel Bakış

### 1. Fonksiyon Gönderme ve Promise

| Kategori           | API Adı                          | Açıklama                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Fonksiyon Gönderme | post(func, args...)             | Bir fonksiyonu veya lambda'yı hemen yürütülmek üzere olay döngüsüne gönderir. Sonucu almak için bir `std::future` döndürür. |
|                    | postDelayed(delayMs, func, args...) | Bir fonksiyonu veya lambda'yı belirtilen milisaniye gecikmesinden sonra yürütülmek üzere olay döngüsüne gönderir. |
|                    | postWithTimeout(func, timeout_ms) | Bir zaman aşımından sonra yürütülecek bir fonksiyon gönderir. İptal için bir `Timer` nesnesi döndürür. |
| Promise            | createPromise<T>()              | `T` türünde manuel bir promise nesnesi oluşturur. Herhangi bir iş parçacığından açıkça tamamlama veya reddetmeye izin verir. |
|                    | postWork(func)                  | CPU yoğun bir fonksiyonu özel bir çalışan iş parçacığında çalıştırır. Sonuç ve zincirleme için bir `Promise` döndürür. |
|                    | postWork(func, timeout)         | Zaman aşımıyla birlikte CPU yoğun bir fonksiyonu çalıştırır. Fonksiyon zamanında tamamlanmazsa promise reddedilir. |
|                    | Promise::set_value(value)       | Bir promise'i bir değerle tamamlar ve zincirlenmiş devamları tetikler.                        |
|                    | Promise::then(callback)         | Promise tamamlandığında yürütülecek bir geri çağrıyı zincirler. Tür dönüşümünü destekler. |
|                    | Promise::catchError(callback)   | Promise bir istisnayla reddedilirse yürütülecek bir hata işleyiciyi zincirler.          |

---

### 2. Coroutine'ler (co_await)

| Kategori           | API Adı                          | Açıklama                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Coroutine Oluşturma | Task<T> function_name()        | `Task<T>` döndüren bir coroutine işlevi oluşturur. Değer döndürmek için `co_return` kullanın.       |
|                    | task.start()                    | Bir coroutine görevinin yürütmesini başlatır. Görev oluşturulduktan sonra çağrılmalıdır.                    |
|                    | task.done()                     | Coroutine'in yürütmeyi tamamlayıp tamamlamadığını kontrol eder.                                                  |
| co_await İşlemleri | co_await awaitWork(func)        | Bir CPU yoğun fonksiyonu arka plan iş parçacığında yürütür. Tamamlanana kadar coroutine'i askıya alır.     |
|                    | co_await awaitPost(func)        | Bir fonksiyonu ana olay döngüsü iş parçacığında yürütür. Tamamlanana kadar coroutine'i askıya alır.          |
|                    | co_await awaitDelay(milliseconds) | Coroutine'i belirtilen süre boyunca askıya alır. Bloklamayan gecikme işlemi.              |
| Hata İşleme        | co_await ile try/catch          | Coroutine'lerle standart C++ istisna işlemeyi kullanın. İstisnalar doğal olarak yayılır.        |

---

### 3. Zamanlayıcı ve Zamanlayıcı Kontrolü

| Kategori      | API Adı                 | Açıklama                                 |
|---------------|-------------------------|---------------------------------------------|
| Zamanlayıcı   | addTimer(cb, delay)     | Belirtilen gecikmeden (ms) sonra bir geri çağrıyı yürüten tek seferlik bir zamanlayıcı oluşturur.   |
|               | addPeriodicTimer(cb, interval) | Verilen aralıkta (ms) bir geri çağrıyı tekrar tekrar yürüten periyodik bir zamanlayıcı oluşturur. |
| Zamanlayıcı Kontrolü | Timer::cancel()  | Zamanlayıcıyı iptal eder ve daha fazla geri çağrıyı engeller.                                  |
|               | Timer::isActive()       | Zamanlayıcının şu anda etkin ve iptal edilmemiş olup olmadığını kontrol eder.                        |
|               | Timer::restart(delay)   | Tek seferlik bir zamanlayıcıyı yeni bir gecikmeyle yeniden başlatır.                                       |

---

### 4. Mesaj ve Handler

| Kategori           | API Adı                  | Açıklama                                |
|--------------------|--------------------------|--------------------------------------------|
| Mesaj Oluşturma    | obtainMessage()           | Boş bir mesaj nesnesi oluşturur.            |
|                    | obtainMessage(what, ...)  | Bir tür kodu ve isteğe bağlı argümanlarla mesaj oluşturur. |
| Mesaj Gönderme     | sendMessage(msg)          | Handler tarafından hemen işlenmek üzere bir mesaj gönderir.   |
|                    | sendMessageDelayed(msg, delay) | Belirtilen gecikmeden (ms) sonra handler'a bir mesaj gönderir. |
| Mesaj Yönetimi     | hasMessages(what)         | Belirli bir türde bekleyen mesaj olup olmadığını kontrol eder.       |
|                    | removeMessages(what)      | Belirli bir türdeki tüm mesajları kuyruktan kaldırır.        |
| İşleme             | dispatchMessage(msg)      | İşlenmek üzere bir mesajı handler'a dağıtır.          |
|                    | handleMessage(msg)        | Mesajları işlemek için handler'ınızda bu yöntemi geçersiz kılın.  |

---

## Örnekler

### 1. Fonksiyon Gönderme ve Promise

**Hata işlemeli zincirlenmiş asenkron iş akışı:**
```cpp
#include "EventLoop.h"
#include <iostream>
#include <stdexcept>
#include <thread>

int computeHeavy(int x) {
    if (x < 0) throw std::runtime_error("Negative input!");
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return x * x;
}

int main() {
    auto looper = std::make_shared<EventLoop>();

    looper->postWork([] { return 10; })
    .then(looper, [looper](int v) {
        std::cout << "First result: " << v << std::endl;
        return looper->postWork([v] { return computeHeavy(v); });
    })
    .then(looper, [](int squared) {
        std::cout << "Squared: " << squared << std::endl;
        return squared / 2;
    })
    .catchError(looper, [](std::exception_ptr ex) {
        try { if (ex) std::rethrow_exception(ex); }
        catch (const std::exception& e) {
            std::cout << "Error: " << e.what() << std::endl;
        }
        return -1;
    })
    .then(looper, [](int final) {
        std::cout << "Final result: " << final << std::endl;
        return 0;
    });

    std::this_thread::sleep_for(std::chrono::milliseconds(500));
    return 0;
}
```

---

### 2. Coroutine'ler (co_await)

**Doğal sözdizimiyle sıralı asenkron işlemler:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // Getirilen verileri simüle et
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // Verileri arka plan iş parçacığında getir
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // Biraz bekle
        co_await looper->awaitDelay(200);
        
        // Ana iş parçacığında işle
        co_await looper->awaitPost([userData]() {
            processUserData(userData);
        });
        
        std::cout << "Workflow completed!" << std::endl;
        
    } catch (const std::exception& e) {
        std::cout << "Workflow error: " << e.what() << std::endl;
    }
}

int main() {
    auto looper = std::make_shared<EventLoop>();
    
    auto task = userWorkflow(looper, 123);
    task.start();
    
    // Tamamlanmayı bekle
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**Coroutine'lerle hata işleme:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>

using namespace executor;

Task<void> errorHandlingExample(std::shared_ptr<EventLoop> looper) {
    try {
        int result = co_await looper->awaitWork([]() -> int {
            throw std::runtime_error("Something went wrong!");
            return 42;
        });
        
        std::cout << "This won't be reached: " << result << std::endl;
        
    } catch (const std::exception& e) {
        std::cout << "Caught error: " << e.what() << std::endl;
        
        // Kurtarma işlemi
        co_await looper->awaitDelay(100);
        std::cout << "Recovery completed" << std::endl;
    }
}

int main() {
    auto looper = std::make_shared<EventLoop>();
    
    auto task = errorHandlingExample(looper);
    task.start();
    
    std::this_thread::sleep_for(std::chrono::seconds(1));
    return 0;
}
```

---

### 3. Zamanlayıcı ve Zamanlayıcı Kontrolü

**Dinamik yeniden başlatma ve iptal içeren periyodik zamanlayıcı:**
```cpp
#include "EventLoop.h"
#include <iostream>
#include <atomic>
#include <thread>

int main() {
    auto looper = std::make_shared<EventLoop>();
    std::atomic<int> count{0};

    auto timer = looper->addPeriodicTimer([&]() {
        std::cout << "Tick: " << ++count << std::endl;
        if (count == 3) {
            std::cout << "Restarting timer with new interval..." << std::endl;
            timer.restart(200);
        }
        if (count == 6) {
            std::cout << "Cancelling timer." << std::endl;
            timer.cancel();
        }
    }, 100);

    std::this_thread::sleep_for(std::chrono::milliseconds(1500));
    return 0;
}
```

---

### 4. Mesaj ve Handler

**Mesaj dağıtımı ve gecikmeli mesajlaşma içeren özel handler:**
```cpp
#include "EventLoop.h"
#include "Handler.h"
#include <iostream>
#include <memory>
#include <thread>

class MyHandler : public Handler {
public:
    MyHandler(std::shared_ptr<EventLoop> looper) : Handler(looper) {}
    void handleMessage(const std::shared_ptr<Message>& msg) override {
        if (msg->what == 1) {
            std::cout << "Process data: " << msg->arg1 << std::endl;
        } else if (msg->what == 2) {
            std::cout << "Delayed event: " << msg->arg2 << std::endl;
        }
    }
};

int main() {
    auto looper = std::make_shared<EventLoop>();
    auto handler = std::make_shared<MyHandler>(looper);

    auto msg1 = handler->obtainMessage(1, 42, 0);
    handler->sendMessage(msg1);

    auto msg2 = handler->obtainMessage(2, 0, 99);
    handler->sendMessageDelayed(msg2, 200);

    std::this_thread::sleep_for(std::chrono::milliseconds(500));
    return 0;
}
```

---

### 5. Birleşik Örnek: Zamanlayıcı ve Promise ile Coroutine'ler

**Hem coroutine'leri hem de promise'leri kullanan iş akışı:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <thread>

using namespace executor;

int fetchData() {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return 123;
}

Task<void> timerTriggeredWorkflow(std::shared_ptr<EventLoop> looper) {
    std::cout << "Waiting for timer..." << std::endl;
    
    // Zamanlayıcı gecikmesini bekle
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Promise sistemiyle veri getir
    auto promise = looper->postWork(fetchData);
    
    // Promise'i coroutine uyumlu sonuca dönüştür
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Promise tamamlanmasını bekle
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // Ana iş parçacığında son işleme
    co_await looper->awaitPost([result]() {
        std::cout << "Final processing: " << result * 2 << std::endl;
    });
}

int main() {
    auto looper = std::make_shared<EventLoop>();
    
    auto task = timerTriggeredWorkflow(looper);
    task.start();
    
    std::this_thread::sleep_for(std::chrono::seconds(1));
    return 0;
}
```

---

## Karşılaştırma: Promise'ler vs Coroutine'ler

| Yön                 | Promise'ler                     | Coroutine'ler                   |
|---------------------|---------------------------------|---------------------------------|
| **Sözdizimi**       | `.then()` ile geri çağrı zincirleri | `co_await` ile sıralı       |
| **Hata İşleme**     | `.catchError()` geri çağrıları  | Standart `try/catch`            |
| **Okunabilirlik**   | İç içe geçebilir                | Senkron kod gibi doğrusal       |
| **Hata Ayıklama**   | Geri çağrı yığınlarıyla daha zor | Doğal hata ayıklama akışı     |
| **Performans**      | Daha düşük ek yük               | Az miktarda coroutine ek yükü   |
| **Kullanım Durumu** | Basit asenkron zincirler        | Karmaşık asenkron iş akışları   |

---

## Derleme

### Gereksinimler

- **C++20 uyumlu derleyici** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **Coroutine desteği**: `-fcoroutines` (GCC) veya `-fcoroutines-ts` (Clang)
- **İsteğe bağlı**: Belgeler için Doxygen

### Derleme Talimatları

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**Coroutine desteği için derleyici bayraklarını kontrol edin:**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## Test Etme

```bash
cd build
make test
ctest --verbose
```

**Coroutine'e özgü testler:**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## Performans

| İşlem            | Verim      | Gecikme | Bellek           |
|------------------|------------|---------|------------------|
| Görev Gönderme   | 1M ops/sec | < 1μs   | 64 bytes/task    |
| Zamanlayıcı Oluşturma | 100K/sec | < 10μs  | 128 bytes/timer  |
| Promise Zinciri  | 500K/sec   | < 5μs   | 256 bytes/chain  |
| Coroutine Görevi | 400K/sec   | < 8μs   | 512 bytes/task   |
| Mesaj Gönderme   | 2M ops/sec | < 0.5μs | 32 bytes/msg     |

---

## Katkıda Bulunma

Katkılarınız memnuniyetle karşılanır! Bir pull request açmadan önce iş akışı, kodlama kuralları ve nasıl derlenip test edileceği için lütfen [CONTRIBUTING.md](../../CONTRIBUTING.md) dosyasını okuyun.

Kısaca:

- **C++20 standart uyumu** — genel başlıklarda derleyiciye özgü uzantılar yok
- **Google C++ Stil Kılavuzu** adlandırma ve biçimlendirme
- Her yeni özellik veya hata düzeltmesi için `uts/` içinde **birim testleri**
- Genel API'ler için **Doxygen yorumları**
- **RAII ve akıllı işaretçiler** — sahiplik taşıyan ham işaretçiler yok
- **Coroutine güvenliği** — `co_await` nesnelerini tamamlanana kadar canlı tutun

---

## Lisans

[MIT Lisansı](../../LICENSE) altında yayınlanmıştır. Kişisel ve ticari kullanım için ücretsizdir.
