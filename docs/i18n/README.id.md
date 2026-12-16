# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · Bahasa Indonesia · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> Framework event loop C++20 berperforma tinggi — pesan yang thread-safe, timer, promise, dan coroutine dalam satu library modern.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework adalah framework event loop modern yang dirancang untuk mengelola tugas asinkron secara efisien dan aman. Framework ini menyediakan arsitektur yang fleksibel untuk menangani pesan, timer, promise, dan coroutine dalam aplikasi C++ multi-thread.

## Daftar Isi

- [Fitur](#fitur)
- [Arsitektur](#arsitektur)
- [Ikhtisar API](#ikhtisar-api)
- [Contoh](#contoh)
- [Pembangunan](#pembangunan)
- [Pengujian](#pengujian)
- [Kinerja](#kinerja)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)

## Fitur

### Komponen Inti

| Komponen            | Deskripsi                          | Fitur Utama                                      |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | Koordinator event loop utama       | Pengiriman thread-safe, integrasi coroutine      |
| **EventQueue**      | Antrean event berperforma tinggi   | Penanganan prioritas, eksekusi tertunda, template |
| **TimerManager**    | Manajemen timer yang presisi       | Timer sekali jalan & periodik, presisi mikrodetik |
| **Promise System**  | Pola asinkron modern (JS A+)       | Kontinuasi yang dapat dirantai, penanganan error |
| **Coroutines System** | Integrasi coroutine C++20        | Sintaks async/await alami, suspend/resume        |
| **Handler Pattern** | Komunikasi berbasis pesan          | Perpesanan gaya Android, pengiriman fleksibel    |
| **CPU Task Executor** | Isolasi tugas bound-CPU          | Perlindungan timeout                             |

### Fitur Lanjutan

- **Dukungan Coroutine C++20**: integrasi co_await native dengan awaitWork, awaitPost, awaitDelay
- **Paradigma Asinkron Ganda**: rantai Promise dan coroutine untuk berbagai kasus penggunaan
- **Manajemen Tugas Asinkron**: pengiriman fungsi dengan future, eksekusi tertunda, alur kerja berbasis promise
- **Timer Presisi Tinggi**: akurasi mikrodetik, dukungan chrono duration, manajemen timer RAII
- **Operasi Thread-Safe**: antrean lock-free, operasi atomik, komunikasi antar-thread yang aman
- **Isolasi Tugas Bound-CPU**: thread tugas bound-CPU terpisah untuk operasi intensif
- **Perpesanan Gaya Android**: pola Handler/Message yang familiar untuk komunikasi terstruktur
- **Desain C++ Modern**: fitur C++20, prinsip RAII, manajemen smart pointer

## Arsitektur

### Ikhtisar Sistem

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### Model Thread dengan Coroutine

```
Thread Utama             Thread Event Loop         Thread Tugas Bound-CPU
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ proses tugas              │
     │ co_await awaitWork()     │ delegasikan               │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (coroutine di-suspend)   │                           │ eksekusi
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ lanjutkan coroutine       │
     │ (coroutine dilanjutkan)  │                           │
```

## Ikhtisar API

### 1. Pengiriman Fungsi & Promise

| Kategori           | Nama API                        | Deskripsi                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Pengiriman Fungsi  | post(func, args...)             | Kirim fungsi atau lambda ke event loop untuk eksekusi segera. Mengembalikan `std::future` untuk mengambil hasil. |
|                    | postDelayed(delayMs, func, args...) | Kirim fungsi atau lambda ke event loop untuk dieksekusi setelah penundaan yang ditentukan dalam milidetik. |
|                    | postWithTimeout(func, timeout_ms) | Kirim fungsi untuk dieksekusi setelah timeout. Mengembalikan objek `Timer` untuk pembatalan. |
| Promise            | createPromise<T>()              | Buat objek promise manual bertipe `T`. Memungkinkan pemenuhan atau penolakan eksplisit dari thread mana pun. |
|                    | postWork(func)                  | Jalankan fungsi bound-CPU di thread worker khusus. Mengembalikan `Promise` untuk hasil dan perantaian. |
|                    | postWork(func, timeout)         | Jalankan fungsi bound-CPU dengan timeout. Jika fungsi tidak selesai tepat waktu, promise ditolak. |
|                    | Promise::set_value(value)       | Penuhi promise dengan sebuah nilai, memicu semua kontinuasi yang dirantai.                        |
|                    | Promise::then(callback)         | Rantai callback yang akan dieksekusi saat promise dipenuhi. Mendukung transformasi tipe. |
|                    | Promise::catchError(callback)   | Rantai penangan error yang akan dieksekusi jika promise ditolak dengan pengecualian.          |

---

### 2. Coroutine (co_await)

| Kategori           | Nama API                        | Deskripsi                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Pembuatan Coroutine | Task<T> function_name()        | Buat fungsi coroutine yang mengembalikan `Task<T>`. Gunakan `co_return` untuk mengembalikan nilai.       |
|                    | task.start()                    | Mulai eksekusi tugas coroutine. Harus dipanggil setelah pembuatan tugas.                    |
|                    | task.done()                     | Periksa apakah coroutine telah menyelesaikan eksekusi.                                                  |
| Operasi co_await   | co_await awaitWork(func)        | Jalankan fungsi bound-CPU di thread latar belakang. Suspend coroutine hingga selesai.     |
|                    | co_await awaitPost(func)        | Jalankan fungsi di thread event loop utama. Suspend coroutine hingga selesai.          |
|                    | co_await awaitDelay(milliseconds) | Suspend coroutine selama durasi yang ditentukan. Operasi penundaan non-blocking.              |
| Penanganan Error   | try/catch dengan co_await       | Gunakan penanganan pengecualian C++ standar dengan coroutine. Pengecualian menyebar secara alami.        |

---

### 3. Timer & Kontrol Timer

| Kategori      | Nama API                | Deskripsi                                 |
|---------------|-------------------------|---------------------------------------------|
| Timer         | addTimer(cb, delay)     | Buat timer sekali jalan yang mengeksekusi callback setelah penundaan yang ditentukan (ms).   |
|               | addPeriodicTimer(cb, interval) | Buat timer periodik yang mengeksekusi callback berulang pada interval yang diberikan (ms). |
| Kontrol Timer | Timer::cancel()         | Batalkan timer, mencegah callback lebih lanjut.                                  |
|               | Timer::isActive()       | Periksa apakah timer saat ini aktif dan belum dibatalkan.                        |
|               | Timer::restart(delay)   | Mulai ulang timer sekali jalan dengan penundaan baru.                                       |

---

### 4. Pesan & Handler

| Kategori           | Nama API                  | Deskripsi                                |
|--------------------|--------------------------|--------------------------------------------|
| Pembuatan Pesan    | obtainMessage()           | Buat objek pesan kosong.            |
|                    | obtainMessage(what, ...)  | Buat pesan dengan kode tipe dan argumen opsional. |
| Pengiriman Pesan   | sendMessage(msg)          | Kirim pesan untuk diproses segera oleh handler.   |
|                    | sendMessageDelayed(msg, delay) | Kirim pesan ke handler setelah penundaan yang ditentukan (ms). |
| Manajemen Pesan    | hasMessages(what)         | Periksa apakah ada pesan tertunda dengan tipe tertentu.       |
|                    | removeMessages(what)      | Hapus semua pesan dengan tipe tertentu dari antrean.        |
| Pemrosesan         | dispatchMessage(msg)      | Distribusikan pesan ke handler untuk diproses.          |
|                    | handleMessage(msg)        | Timpa metode ini di handler Anda untuk memproses pesan.  |

---

## Contoh

### 1. Pengiriman Fungsi & Promise

**Alur kerja asinkron berantai dengan penanganan error:**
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

### 2. Coroutine (co_await)

**Operasi asinkron berurutan dengan sintaks alami:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // Simulasikan data yang diambil
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // Ambil data di thread latar belakang
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // Tunggu sebentar
        co_await looper->awaitDelay(200);
        
        // Proses di thread utama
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
    
    // Tunggu hingga selesai
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**Penanganan error dengan coroutine:**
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
        
        // Operasi pemulihan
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

### 3. Timer & Kontrol Timer

**Timer periodik dengan restart dinamis dan pembatalan:**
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

### 4. Pesan & Handler

**Handler khusus dengan pengiriman pesan dan perpesanan tertunda:**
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

### 5. Contoh Gabungan: Coroutine dengan Timer dan Promise

**Alur kerja menggunakan coroutine dan promise sekaligus:**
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
    
    // Tunggu penundaan timer
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Ambil data menggunakan sistem Promise
    auto promise = looper->postWork(fetchData);
    
    // Konversi promise menjadi hasil yang kompatibel dengan coroutine
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Tunggu penyelesaian promise
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // Pemrosesan akhir di thread utama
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

## Perbandingan: Promise vs Coroutine

| Aspek               | Promise                         | Coroutine                       |
|---------------------|---------------------------------|---------------------------------|
| **Sintaks**         | Rantai callback dengan `.then()` | Berurutan dengan `co_await`    |
| **Penanganan Error** | Callback `.catchError()`       | `try/catch` standar             |
| **Keterbacaan**     | Bisa menjadi bersarang          | Linear, seperti kode sinkron    |
| **Debugging**       | Lebih sulit dengan tumpukan callback | Alur debugging alami       |
| **Kinerja**         | Overhead lebih rendah           | Sedikit overhead coroutine      |
| **Kasus Penggunaan** | Rantai asinkron sederhana      | Alur kerja asinkron kompleks    |

---

## Pembangunan

### Persyaratan

- **Kompiler yang kompatibel dengan C++20** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **Dukungan coroutine**: `-fcoroutines` (GCC) atau `-fcoroutines-ts` (Clang)
- **Opsional**: Doxygen untuk dokumentasi

### Instruksi Pembangunan

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**Untuk dukungan coroutine, pastikan flag kompiler:**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## Pengujian

```bash
cd build
make test
ctest --verbose
```

**Tes khusus coroutine:**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## Kinerja

| Operasi          | Throughput | Latensi | Memori           |
|------------------|------------|---------|------------------|
| Pengiriman Tugas | 1M ops/sec | < 1μs   | 64 bytes/task    |
| Pembuatan Timer  | 100K/sec   | < 10μs  | 128 bytes/timer  |
| Rantai Promise   | 500K/sec   | < 5μs   | 256 bytes/chain  |
| Tugas Coroutine  | 400K/sec   | < 8μs   | 512 bytes/task   |
| Pengiriman Pesan | 2M ops/sec | < 0.5μs | 32 bytes/msg     |

---

## Kontribusi

Kontribusi sangat diterima! Silakan baca [CONTRIBUTING.md](../../CONTRIBUTING.md) untuk alur kerja, konvensi kode, dan cara membangun serta menguji sebelum membuka pull request.

Singkatnya:

- **Kepatuhan standar C++20** — tidak ada ekstensi khusus kompiler di header publik
- Penamaan dan pemformatan **Google C++ Style Guide**
- **Unit test** di `uts/` untuk setiap fitur baru atau perbaikan bug
- **Komentar Doxygen** untuk API publik
- **RAII dan smart pointer** — tidak ada raw pointer yang memiliki kepemilikan
- **Keamanan coroutine** — jaga objek `co_await` tetap hidup hingga selesai

---

## Lisensi

Dirilis di bawah [Lisensi MIT](../../LICENSE). Gratis untuk penggunaan pribadi dan komersial.
