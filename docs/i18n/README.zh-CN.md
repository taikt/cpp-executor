# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · 简体中文 · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> 高性能的 C++20 事件循环框架 —— 在一个现代库中集成了线程安全的消息、定时器、Promise 与协程。

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework 是一个现代事件循环框架，旨在高效且安全地管理异步任务。它提供灵活的架构，用于在多线程 C++ 应用中处理消息、定时器、Promise 和协程。

## 目录

- [特性](#特性)
- [架构](#架构)
- [API 概览](#api-概览)
- [示例](#示例)
- [构建](#构建)
- [测试](#测试)
- [性能](#性能)
- [贡献](#贡献)
- [许可证](#许可证)

## 特性

### 核心组件

| 组件                | 描述                               | 关键特性                                         |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | 主事件循环协调器                   | 线程安全投递、协程集成                           |
| **EventQueue**      | 高性能事件队列                     | 优先级处理、延迟执行、模板                       |
| **TimerManager**    | 精确的定时器管理                   | 一次性与周期性定时器、微秒级精度                 |
| **Promise System**  | 现代异步模式 (JS A+)               | 可链式延续、错误处理                             |
| **Coroutines System** | C++20 协程集成                   | 自然的 async/await 语法、挂起/恢复               |
| **Handler Pattern** | 基于消息的通信                     | Android 风格消息机制、灵活分发                   |
| **CPU Task Executor** | CPU 密集型任务隔离               | 超时保护                                         |

### 高级特性

- **C++20 协程支持**：原生 co_await 集成，支持 awaitWork、awaitPost、awaitDelay
- **双异步范式**：同时提供 Promise 链和协程以适配不同使用场景
- **异步任务管理**：带 future 的函数投递、延迟执行、基于 Promise 的工作流
- **高精度定时器**：微秒级精度、chrono 时长支持、RAII 定时器管理
- **线程安全操作**：无锁队列、原子操作、安全的跨线程通信
- **CPU 密集型任务隔离**：为密集运算提供独立的 CPU 任务线程
- **Android 风格消息**：熟悉的 Handler/Message 模式，用于结构化通信
- **现代 C++ 设计**：C++20 特性、RAII 原则、智能指针管理

## 架构

### 系统概览

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### 带协程的线程模型

```
主线程                   事件循环线程               CPU 密集型任务线程
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ 处理任务                  │
     │ co_await awaitWork()     │ 委托                      │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (协程挂起)               │                           │ 执行
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ 恢复协程                  │
     │ (协程恢复)               │                           │
```

## API 概览

### 1. 函数投递与 Promise

| 类别               | API 名称                        | 描述                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| 函数投递           | post(func, args...)             | 将函数或 lambda 投递到事件循环以立即执行。返回 `std::future` 以获取结果。 |
|                    | postDelayed(delayMs, func, args...) | 将函数或 lambda 投递到事件循环，在指定延迟（毫秒）后执行。 |
|                    | postWithTimeout(func, timeout_ms) | 投递一个在超时后执行的函数。返回 `Timer` 对象以进行取消。 |
| Promise            | createPromise<T>()              | 创建一个类型为 `T` 的手动 promise 对象。允许从任意线程显式地完成或拒绝。 |
|                    | postWork(func)                  | 在专用工作线程中运行 CPU 密集型函数。返回 `Promise` 以获取结果并进行链式调用。 |
|                    | postWork(func, timeout)         | 在超时限制下运行 CPU 密集型函数。如果函数未及时完成，则 promise 被拒绝。 |
|                    | Promise::set_value(value)       | 用一个值来完成 promise，触发所有链式延续。                        |
|                    | Promise::then(callback)         | 链接一个回调，在 promise 完成时执行。支持类型转换。 |
|                    | Promise::catchError(callback)   | 链接一个错误处理器，在 promise 因异常被拒绝时执行。          |

---

### 2. 协程 (co_await)

| 类别               | API 名称                        | 描述                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| 协程创建           | Task<T> function_name()         | 创建返回 `Task<T>` 的协程函数。使用 `co_return` 返回值。       |
|                    | task.start()                    | 开始执行协程任务。必须在任务创建之后调用。                    |
|                    | task.done()                     | 检查协程是否已完成执行。                                                  |
| co_await 操作      | co_await awaitWork(func)        | 在后台线程执行 CPU 密集型函数。挂起协程直到完成。     |
|                    | co_await awaitPost(func)        | 在主事件循环线程执行函数。挂起协程直到完成。          |
|                    | co_await awaitDelay(milliseconds) | 将协程挂起指定时长。非阻塞的延迟操作。              |
| 错误处理           | 配合 co_await 的 try/catch      | 在协程中使用标准 C++ 异常处理。异常会自然传播。        |

---

### 3. 定时器与定时器控制

| 类别          | API 名称                | 描述                                 |
|---------------|-------------------------|---------------------------------------------|
| 定时器        | addTimer(cb, delay)     | 创建一个一次性定时器，在指定延迟（毫秒）后执行回调。   |
|               | addPeriodicTimer(cb, interval) | 创建一个周期性定时器，按给定间隔（毫秒）重复执行回调。 |
| 定时器控制    | Timer::cancel()         | 取消定时器，阻止后续回调。                                  |
|               | Timer::isActive()       | 检查定时器当前是否处于活动状态且未被取消。                        |
|               | Timer::restart(delay)   | 以新的延迟重新启动一次性定时器。                                       |

---

### 4. 消息与 Handler

| 类别               | API 名称                  | 描述                                |
|--------------------|--------------------------|--------------------------------------------|
| 消息创建           | obtainMessage()           | 创建一个空消息对象。            |
|                    | obtainMessage(what, ...)  | 创建一个带类型码和可选参数的消息。 |
| 消息发送           | sendMessage(msg)          | 发送消息以便由处理器立即处理。   |
|                    | sendMessageDelayed(msg, delay) | 在指定延迟（毫秒）后将消息发送给处理器。 |
| 消息管理           | hasMessages(what)         | 检查是否存在给定类型的待处理消息。       |
|                    | removeMessages(what)      | 从队列中移除给定类型的所有消息。        |
| 处理               | dispatchMessage(msg)      | 将消息分发给处理器进行处理。          |
|                    | handleMessage(msg)        | 在你的处理器中重写此方法以处理消息。  |

---

## 示例

### 1. 函数投递与 Promise

**带错误处理的链式异步工作流：**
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

### 2. 协程 (co_await)

**具有自然语法的顺序异步操作：**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // 模拟获取到的数据
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // 在后台线程获取数据
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // 稍作等待
        co_await looper->awaitDelay(200);
        
        // 在主线程处理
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
    
    // 等待完成
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**使用协程进行错误处理：**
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
        
        // 恢复操作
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

### 3. 定时器与定时器控制

**带动态重启和取消的周期性定时器：**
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

### 4. 消息与 Handler

**带消息分发和延迟消息的自定义处理器：**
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

### 5. 综合示例：协程结合定时器与 Promise

**同时使用协程和 Promise 的工作流：**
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
    
    // 等待定时器延迟
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // 使用 Promise 系统获取数据
    auto promise = looper->postWork(fetchData);
    
    // 将 promise 转换为协程兼容的结果
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // 等待 promise 完成
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // 在主线程进行最终处理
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

## 对比：Promise 与协程

| 方面                | Promise                          | 协程                            |
|---------------------|----------------------------------|---------------------------------|
| **语法**            | 使用 `.then()` 的回调链          | 使用 `co_await` 的顺序写法      |
| **错误处理**        | `.catchError()` 回调             | 标准 `try/catch`                |
| **可读性**          | 可能变得嵌套                     | 线性，如同同步代码              |
| **调试**            | 回调栈使调试更难                 | 自然的调试流程                  |
| **性能**            | 开销更低                         | 略有协程开销                    |
| **使用场景**        | 简单的异步链                     | 复杂的异步工作流                |

---

## 构建

### 要求

- **兼容 C++20 的编译器**（GCC 10+、Clang 10+、MSVC 2019+）
- **CMake 3.12+**
- **协程支持**：`-fcoroutines` (GCC) 或 `-fcoroutines-ts` (Clang)
- **可选**：用于文档的 Doxygen

### 构建说明

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**为支持协程，请确保编译器标志：**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## 测试

```bash
cd build
make test
ctest --verbose
```

**协程专用测试：**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## 性能

| 操作             | 吞吐量     | 延迟    | 内存             |
|------------------|------------|---------|------------------|
| 任务投递         | 1M ops/sec | < 1μs   | 64 bytes/task    |
| 定时器创建       | 100K/sec   | < 10μs  | 128 bytes/timer  |
| Promise 链       | 500K/sec   | < 5μs   | 256 bytes/chain  |
| 协程任务         | 400K/sec   | < 8μs   | 512 bytes/task   |
| 消息发送         | 2M ops/sec | < 0.5μs | 32 bytes/msg     |

---

## 贡献

欢迎贡献！请先阅读 [CONTRIBUTING.md](../../CONTRIBUTING.md)，了解工作流程、编码规范以及在提交 pull request 之前如何构建和测试。

简要来说：

- **符合 C++20 标准** —— 公共头文件中不使用编译器特定扩展
- 采用 **Google C++ 风格指南** 的命名与格式
- 每个新功能或缺陷修复都要在 `uts/` 中添加 **单元测试**
- 为公共 API 编写 **Doxygen 注释**
- **RAII 与智能指针** —— 不使用拥有所有权的裸指针
- **协程安全** —— 保持 `co_await` 对象存活直至完成

---

## 许可证

基于 [MIT 许可证](../../LICENSE) 发布。个人和商业用途均可免费使用。
