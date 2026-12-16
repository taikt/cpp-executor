# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · Tiếng Việt

> Một framework event loop C++20 hiệu năng cao — an toàn đa luồng cho message, timer, promise và coroutine trong một thư viện hiện đại duy nhất.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework là một framework event loop hiện đại được thiết kế để quản lý các tác vụ bất đồng bộ một cách hiệu quả và an toàn. Nó cung cấp kiến trúc linh hoạt để xử lý message, timer, promise và coroutine trong các ứng dụng C++ đa luồng.

## Mục lục

- [Tính năng](#tính-năng)
- [Kiến trúc](#kiến-trúc)
- [Tổng quan API](#tổng-quan-api)
- [Ví dụ](#ví-dụ)
- [Xây dựng](#xây-dựng)
- [Kiểm thử](#kiểm-thử)
- [Hiệu năng](#hiệu-năng)
- [Đóng góp](#đóng-góp)
- [Giấy phép](#giấy-phép)

## Tính năng

### Thành phần cốt lõi

| Thành phần          | Mô tả                              | Tính năng chính                                  |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | Bộ điều phối vòng lặp sự kiện chính | Gửi an toàn đa luồng, tích hợp coroutine       |
| **EventQueue**      | Hàng đợi sự kiện hiệu năng cao     | Xử lý ưu tiên, thực thi trì hoãn, template       |
| **TimerManager**    | Quản lý timer chính xác            | Timer một lần & định kỳ, độ chính xác microsecond |
| **Promise System**  | Mẫu bất đồng bộ hiện đại (JS A+)   | Continuation có thể chuỗi, xử lý lỗi             |
| **Coroutines System** | Tích hợp coroutine C++20         | Cú pháp async/await tự nhiên, tạm dừng/tiếp tục  |
| **Handler Pattern** | Giao tiếp dựa trên message         | Nhắn tin kiểu Android, điều phối linh hoạt       |
| **CPU Task Executor** | Cô lập tác vụ CPU-bound          | Bảo vệ timeout                                   |

### Tính năng nâng cao

- **Hỗ trợ coroutine C++20**: tích hợp co_await gốc với awaitWork, awaitPost, awaitDelay
- **Mô hình bất đồng bộ kép**: cả chuỗi Promise lẫn coroutine cho các trường hợp sử dụng khác nhau
- **Quản lý tác vụ bất đồng bộ**: gửi hàm kèm future, thực thi trì hoãn, luồng công việc dựa trên promise
- **Timer độ chính xác cao**: độ chính xác microsecond, hỗ trợ chrono duration, quản lý timer theo RAII
- **Thao tác an toàn đa luồng**: hàng đợi lock-free, thao tác nguyên tử, giao tiếp an toàn giữa các luồng
- **Cô lập tác vụ CPU-bound**: luồng tác vụ CPU-bound riêng cho các thao tác tính toán nặng
- **Nhắn tin kiểu Android**: mẫu Handler/Message quen thuộc cho giao tiếp có cấu trúc
- **Thiết kế C++ hiện đại**: các tính năng C++20, nguyên lý RAII, quản lý bằng smart pointer

## Kiến trúc

### Tổng quan hệ thống

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### Mô hình luồng với coroutine

```
Luồng chính             Luồng event loop            Luồng tác vụ CPU-bound
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ xử lý tác vụ              │
     │ co_await awaitWork()     │ ủy thác                   │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (coroutine tạm dừng)     │                           │ thực thi
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ tiếp tục coroutine        │
     │ (coroutine tiếp tục)     │                           │
```

## Tổng quan API

### 1. Gửi hàm & Promise

| Hạng mục             | Tên API                         | Mô tả                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| Gửi hàm            | post(func, args...)             | Gửi một hàm hoặc lambda vào event loop để thực thi ngay. Trả về `std::future` để lấy kết quả. |
|                    | postDelayed(delayMs, func, args...) | Gửi một hàm hoặc lambda vào event loop để thực thi sau một khoảng trễ tính bằng milisecond. |
|                    | postWithTimeout(func, timeout_ms) | Gửi một hàm để thực thi sau một khoảng timeout. Trả về đối tượng `Timer` để hủy. |
| Promise            | createPromise<T>()              | Tạo một đối tượng promise thủ công kiểu `T`. Cho phép hoàn thành hoặc từ chối tường minh từ bất kỳ luồng nào. |
|                    | postWork(func)                  | Chạy một hàm CPU-bound trong một luồng worker chuyên dụng. Trả về `Promise` để lấy kết quả và chuỗi. |
|                    | postWork(func, timeout)         | Chạy một hàm CPU-bound kèm timeout. Nếu hàm không hoàn thành đúng hạn, promise bị từ chối. |
|                    | Promise::set_value(value)       | Hoàn thành một promise với một giá trị, kích hoạt mọi continuation đã chuỗi.      |
|                    | Promise::then(callback)         | Chuỗi một callback sẽ thực thi khi promise được hoàn thành. Hỗ trợ chuyển đổi kiểu. |
|                    | Promise::catchError(callback)   | Chuỗi một trình xử lý lỗi sẽ thực thi nếu promise bị từ chối do exception.       |

---

### 2. Coroutine (co_await)

| Hạng mục             | Tên API                         | Mô tả                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| Tạo coroutine      | Task<T> function_name()         | Tạo một hàm coroutine trả về `Task<T>`. Dùng `co_return` để trả về giá trị.         |
|                    | task.start()                    | Bắt đầu thực thi một tác vụ coroutine. Phải được gọi sau khi tạo tác vụ.           |
|                    | task.done()                     | Kiểm tra xem coroutine đã hoàn thành thực thi hay chưa.                             |
| Thao tác co_await  | co_await awaitWork(func)        | Thực thi một hàm CPU-bound trên luồng nền. Tạm dừng coroutine cho đến khi hoàn tất. |
|                    | co_await awaitPost(func)        | Thực thi một hàm trên luồng event loop chính. Tạm dừng coroutine cho đến khi hoàn tất. |
|                    | co_await awaitDelay(milliseconds) | Tạm dừng coroutine trong khoảng thời gian chỉ định. Thao tác trễ không chặn.     |
| Xử lý lỗi          | try/catch với co_await          | Dùng xử lý exception C++ chuẩn với coroutine. Exception được lan truyền tự nhiên.   |

---

### 3. Timer & điều khiển Timer

| Hạng mục      | Tên API                 | Mô tả                                 |
|---------------|-------------------------|---------------------------------------------|
| Timer         | addTimer(cb, delay)     | Tạo timer một lần thực thi callback sau khoảng trễ chỉ định (ms).   |
|               | addPeriodicTimer(cb, interval) | Tạo timer định kỳ thực thi callback lặp lại theo khoảng thời gian đã cho (ms). |
| Điều khiển Timer | Timer::cancel()      | Hủy timer, ngăn các callback tiếp theo.                                  |
|               | Timer::isActive()       | Kiểm tra xem timer có đang hoạt động và chưa bị hủy hay không.                        |
|               | Timer::restart(delay)   | Khởi động lại timer một lần với khoảng trễ mới.                                       |

---

### 4. Message & Handler

| Hạng mục            | Tên API                 | Mô tả                                |
|--------------------|--------------------------|--------------------------------------------|
| Tạo message        | obtainMessage()           | Tạo một đối tượng message rỗng.            |
|                    | obtainMessage(what, ...)  | Tạo một message với mã kiểu và các đối số tùy chọn. |
| Gửi message        | sendMessage(msg)          | Gửi message để handler xử lý ngay lập tức.   |
|                    | sendMessageDelayed(msg, delay) | Gửi message đến handler sau khoảng trễ chỉ định (ms). |
| Quản lý message    | hasMessages(what)         | Kiểm tra xem có message đang chờ thuộc một kiểu cụ thể hay không.       |
|                    | removeMessages(what)      | Xóa tất cả các message thuộc một kiểu cụ thể khỏi hàng đợi.        |
| Xử lý              | dispatchMessage(msg)      | Điều phối một message đến handler để xử lý.          |
|                    | handleMessage(msg)        | Ghi đè phương thức này trong handler của bạn để xử lý message.  |

---

## Ví dụ

### 1. Gửi hàm & Promise

**Luồng công việc bất đồng bộ có chuỗi kèm xử lý lỗi:**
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

**Thao tác bất đồng bộ tuần tự với cú pháp tự nhiên:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // Mô phỏng dữ liệu đã lấy
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // Lấy dữ liệu trên luồng nền
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // Chờ một chút
        co_await looper->awaitDelay(200);
        
        // Xử lý trên luồng chính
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
    
    // Chờ hoàn thành
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**Xử lý lỗi với coroutine:**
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
        
        // Thao tác phục hồi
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

### 3. Timer & điều khiển Timer

**Timer định kỳ với khởi động lại động và hủy:**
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

### 4. Message & Handler

**Handler tùy chỉnh với điều phối message và nhắn tin trì hoãn:**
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

### 5. Ví dụ kết hợp: Coroutine với Timer và Promise

**Luồng công việc dùng cả coroutine và promise:**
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
    
    // Chờ khoảng trễ của timer
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Lấy dữ liệu bằng hệ thống Promise
    auto promise = looper->postWork(fetchData);
    
    // Chuyển promise thành kết quả tương thích với coroutine
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Chờ promise hoàn thành
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // Xử lý cuối trên luồng chính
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

## So sánh: Promise vs Coroutine

| Khía cạnh           | Promise                          | Coroutine                       |
|---------------------|----------------------------------|---------------------------------|
| **Cú pháp**         | Chuỗi callback với `.then()`     | Tuần tự với `co_await`          |
| **Xử lý lỗi**       | Callback `.catchError()`         | `try/catch` chuẩn               |
| **Khả năng đọc**    | Có thể trở nên lồng nhau          | Tuyến tính, như mã đồng bộ      |
| **Gỡ lỗi**          | Khó hơn với ngăn xếp callback    | Luồng gỡ lỗi tự nhiên           |
| **Hiệu năng**       | Chi phí thấp hơn                 | Chi phí coroutine nhẹ           |
| **Trường hợp dùng** | Chuỗi bất đồng bộ đơn giản       | Luồng công việc bất đồng bộ phức tạp |

---

## Xây dựng

### Yêu cầu

- **Trình biên dịch tương thích C++20** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **Hỗ trợ coroutine**: `-fcoroutines` (GCC) hoặc `-fcoroutines-ts` (Clang)
- **Tùy chọn**: Doxygen cho tài liệu

### Hướng dẫn xây dựng

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**Để hỗ trợ coroutine, hãy đảm bảo các cờ biên dịch:**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## Kiểm thử

```bash
cd build
make test
ctest --verbose
```

**Kiểm thử dành riêng cho coroutine:**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## Hiệu năng

| Thao tác         | Thông lượng | Độ trễ  | Bộ nhớ           |
|------------------|-------------|---------|------------------|
| Gửi tác vụ      | 1M ops/sec  | < 1μs   | 64 bytes/task    |
| Tạo timer        | 100K/sec    | < 10μs  | 128 bytes/timer  |
| Chuỗi Promise    | 500K/sec    | < 5μs   | 256 bytes/chain  |
| Tác vụ Coroutine | 400K/sec    | < 8μs   | 512 bytes/task   |
| Gửi message      | 2M ops/sec  | < 0.5μs | 32 bytes/msg     |

---

## Đóng góp

Chào mừng mọi đóng góp! Vui lòng đọc [CONTRIBUTING.md](../../CONTRIBUTING.md) để biết quy trình làm việc, quy ước mã hóa cũng như cách xây dựng và kiểm thử trước khi mở pull request.

Tóm tắt:

- **Tuân thủ tiêu chuẩn C++20** — không dùng phần mở rộng riêng của trình biên dịch trong các header công khai
- Quy ước đặt tên và định dạng theo **Google C++ Style Guide**
- **Unit test** trong `uts/` cho mỗi tính năng mới hoặc bản sửa lỗi
- **Chú thích Doxygen** cho các API công khai
- **RAII và smart pointer** — không dùng con trỏ thô sở hữu
- **An toàn coroutine** — giữ các đối tượng `co_await` sống cho đến khi hoàn tất

---

## Giấy phép

Phát hành theo [Giấy phép MIT](../../LICENSE). Miễn phí cho cả mục đích cá nhân và thương mại.
