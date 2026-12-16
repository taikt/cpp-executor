# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · 한국어 · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> 고성능 C++20 이벤트 루프 프레임워크 — 스레드 안전한 메시지, 타이머, Promise, 코루틴을 하나의 모던 라이브러리에 담았습니다.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework는 비동기 작업을 효율적이고 안전하게 관리하도록 설계된 모던 이벤트 루프 프레임워크입니다. 멀티스레드 C++ 애플리케이션에서 메시지, 타이머, Promise, 코루틴을 다루기 위한 유연한 아키텍처를 제공합니다.

## 목차

- [기능](#기능)
- [아키텍처](#아키텍처)
- [API 개요](#api-개요)
- [예제](#예제)
- [빌드](#빌드)
- [테스트](#테스트)
- [성능](#성능)
- [기여](#기여)
- [라이선스](#라이선스)

## 기능

### 핵심 컴포넌트

| 컴포넌트            | 설명                               | 주요 기능                                        |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | 메인 이벤트 루프 코디네이터        | 스레드 안전한 게시, 코루틴 통합                 |
| **EventQueue**      | 고성능 이벤트 큐                   | 우선순위 처리, 지연 실행, 템플릿                 |
| **TimerManager**    | 정밀한 타이머 관리                 | 일회성 및 주기적 타이머, 마이크로초 정밀도       |
| **Promise System**  | 모던 비동기 패턴 (JS A+)           | 체인 가능한 컨티뉴에이션, 오류 처리              |
| **Coroutines System** | C++20 코루틴 통합                | 자연스러운 async/await 문법, 중단/재개           |
| **Handler Pattern** | 메시지 기반 통신                   | Android 스타일 메시징, 유연한 디스패치           |
| **CPU Task Executor** | CPU 집약 작업 격리               | 타임아웃 보호                                    |

### 고급 기능

- **C++20 코루틴 지원**: awaitWork, awaitPost, awaitDelay를 갖춘 네이티브 co_await 통합
- **이중 비동기 패러다임**: 용도에 따라 Promise 체인과 코루틴 모두 제공
- **비동기 작업 관리**: future와 함께하는 함수 게시, 지연 실행, Promise 기반 워크플로
- **고정밀 타이머**: 마이크로초 정확도, chrono duration 지원, RAII 타이머 관리
- **스레드 안전 연산**: 락프리 큐, 원자적 연산, 안전한 스레드 간 통신
- **CPU 집약 작업 격리**: 집중 연산을 위한 별도 CPU 작업 스레드
- **Android 스타일 메시징**: 구조화된 통신을 위한 익숙한 Handler/Message 패턴
- **모던 C++ 설계**: C++20 기능, RAII 원칙, 스마트 포인터 관리

## 아키텍처

### 시스템 개요

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### 코루틴을 갖춘 스레드 모델

```
메인 스레드              이벤트 루프 스레드          CPU 집약 작업 스레드
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ 작업 처리                 │
     │ co_await awaitWork()     │ 위임                      │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (코루틴 중단)            │                           │ 실행
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ 코루틴 재개               │
     │ (코루틴 재개)            │                           │
```

## API 개요

### 1. 함수 게시 및 Promise

| 카테고리           | API 이름                        | 설명                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| 함수 게시          | post(func, args...)             | 함수 또는 람다를 이벤트 루프에 게시하여 즉시 실행합니다. 결과 조회용 `std::future`를 반환합니다. |
|                    | postDelayed(delayMs, func, args...) | 함수 또는 람다를 이벤트 루프에 게시하여 지정된 지연(밀리초) 후 실행합니다. |
|                    | postWithTimeout(func, timeout_ms) | 타임아웃 후 실행되는 함수를 게시합니다. 취소용 `Timer` 객체를 반환합니다. |
| Promise            | createPromise<T>()              | `T` 타입의 수동 Promise 객체를 생성합니다. 임의의 스레드에서 명시적으로 완료하거나 거부할 수 있습니다. |
|                    | postWork(func)                  | 전용 워커 스레드에서 CPU 집약 함수를 실행합니다. 결과 및 체이닝용 `Promise`를 반환합니다. |
|                    | postWork(func, timeout)         | 타임아웃과 함께 CPU 집약 함수를 실행합니다. 함수가 제때 완료되지 않으면 Promise가 거부됩니다. |
|                    | Promise::set_value(value)       | 값으로 Promise를 완료하고 연결된 컨티뉴에이션을 트리거합니다.                        |
|                    | Promise::then(callback)         | Promise가 완료될 때 실행되는 콜백을 체인합니다. 타입 변환을 지원합니다. |
|                    | Promise::catchError(callback)   | Promise가 예외로 거부될 때 실행되는 오류 핸들러를 체인합니다.          |

---

### 2. 코루틴 (co_await)

| 카테고리           | API 이름                        | 설명                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| 코루틴 생성        | Task<T> function_name()         | `Task<T>`를 반환하는 코루틴 함수를 생성합니다. 값을 반환하려면 `co_return`을 사용합니다.       |
|                    | task.start()                    | 코루틴 작업 실행을 시작합니다. 작업 생성 후에 호출해야 합니다.                    |
|                    | task.done()                     | 코루틴 실행이 완료되었는지 확인합니다.                                                  |
| co_await 연산      | co_await awaitWork(func)        | 백그라운드 스레드에서 CPU 집약 함수를 실행합니다. 완료까지 코루틴을 중단합니다.     |
|                    | co_await awaitPost(func)        | 메인 이벤트 루프 스레드에서 함수를 실행합니다. 완료까지 코루틴을 중단합니다.          |
|                    | co_await awaitDelay(milliseconds) | 지정한 시간 동안 코루틴을 중단합니다. 논블로킹 지연 연산입니다.              |
| 오류 처리          | co_await와 함께 try/catch       | 코루틴에서 표준 C++ 예외 처리를 사용합니다. 예외는 자연스럽게 전파됩니다.        |

---

### 3. 타이머 및 타이머 제어

| 카테고리      | API 이름                | 설명                                 |
|---------------|-------------------------|---------------------------------------------|
| 타이머        | addTimer(cb, delay)     | 지정된 지연(밀리초) 후 콜백을 실행하는 일회성 타이머를 생성합니다.   |
|               | addPeriodicTimer(cb, interval) | 주어진 간격(밀리초)으로 콜백을 반복 실행하는 주기적 타이머를 생성합니다. |
| 타이머 제어   | Timer::cancel()         | 타이머를 취소하여 이후 콜백을 방지합니다.                                  |
|               | Timer::isActive()       | 타이머가 현재 활성 상태이고 취소되지 않았는지 확인합니다.                        |
|               | Timer::restart(delay)   | 새로운 지연으로 일회성 타이머를 재시작합니다.                                       |

---

### 4. 메시지 및 Handler

| 카테고리           | API 이름                  | 설명                                |
|--------------------|--------------------------|--------------------------------------------|
| 메시지 생성        | obtainMessage()           | 빈 메시지 객체를 생성합니다.            |
|                    | obtainMessage(what, ...)  | 타입 코드와 선택적 인수가 있는 메시지를 생성합니다. |
| 메시지 전송        | sendMessage(msg)          | 핸들러가 즉시 처리하도록 메시지를 전송합니다.   |
|                    | sendMessageDelayed(msg, delay) | 지정된 지연(밀리초) 후 핸들러에게 메시지를 전송합니다. |
| 메시지 관리        | hasMessages(what)         | 지정된 타입의 대기 중인 메시지가 있는지 확인합니다.       |
|                    | removeMessages(what)      | 큐에서 지정된 타입의 모든 메시지를 제거합니다.        |
| 처리               | dispatchMessage(msg)      | 처리를 위해 메시지를 핸들러로 디스패치합니다.          |
|                    | handleMessage(msg)        | 메시지를 처리하려면 핸들러에서 이 메서드를 오버라이드합니다.  |

---

## 예제

### 1. 함수 게시 및 Promise

**오류 처리를 포함한 체인 비동기 워크플로:**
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

### 2. 코루틴 (co_await)

**자연스러운 문법의 순차 비동기 연산:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // 가져온 데이터 시뮬레이션
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // 백그라운드 스레드에서 데이터 가져오기
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // 잠시 대기
        co_await looper->awaitDelay(200);
        
        // 메인 스레드에서 처리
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
    
    // 완료 대기
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**코루틴을 사용한 오류 처리:**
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
        
        // 복구 작업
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

### 3. 타이머 및 타이머 제어

**동적 재시작과 취소를 갖춘 주기적 타이머:**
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

### 4. 메시지 및 Handler

**메시지 디스패치와 지연 메시징을 갖춘 사용자 정의 핸들러:**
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

### 5. 결합 예제: 코루틴 + 타이머 + Promise

**코루틴과 Promise를 모두 사용하는 워크플로:**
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
    
    // 타이머 지연 대기
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Promise 시스템으로 데이터 가져오기
    auto promise = looper->postWork(fetchData);
    
    // Promise를 코루틴 호환 결과로 변환
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Promise 완료 대기
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // 메인 스레드에서 최종 처리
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

## 비교: Promise와 코루틴

| 측면                | Promise                          | 코루틴                          |
|---------------------|----------------------------------|---------------------------------|
| **문법**            | `.then()`을 사용한 콜백 체인     | `co_await`을 사용한 순차적 작성 |
| **오류 처리**       | `.catchError()` 콜백             | 표준 `try/catch`                |
| **가독성**          | 중첩될 수 있음                   | 동기 코드처럼 선형적            |
| **디버깅**          | 콜백 스택으로 더 어려움          | 자연스러운 디버깅 흐름          |
| **성능**            | 더 낮은 오버헤드                 | 약간의 코루틴 오버헤드          |
| **사용 사례**       | 단순한 비동기 체인               | 복잡한 비동기 워크플로          |

---

## 빌드

### 요구 사항

- **C++20 호환 컴파일러** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **코루틴 지원**: `-fcoroutines` (GCC) 또는 `-fcoroutines-ts` (Clang)
- **선택 사항**: 문서용 Doxygen

### 빌드 지침

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**코루틴 지원을 위해 컴파일러 플래그를 확인하세요:**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## 테스트

```bash
cd build
make test
ctest --verbose
```

**코루틴 전용 테스트:**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## 성능

| 작업             | 처리량     | 지연 시간 | 메모리           |
|------------------|------------|-----------|------------------|
| 작업 게시        | 1M ops/sec | < 1μs     | 64 bytes/task    |
| 타이머 생성      | 100K/sec   | < 10μs    | 128 bytes/timer  |
| Promise 체인     | 500K/sec   | < 5μs     | 256 bytes/chain  |
| 코루틴 작업      | 400K/sec   | < 8μs     | 512 bytes/task   |
| 메시지 전송      | 2M ops/sec | < 0.5μs   | 32 bytes/msg     |

---

## 기여

기여를 환영합니다! 풀 리퀘스트를 열기 전에 워크플로, 코딩 규칙, 빌드 및 테스트 방법은 [CONTRIBUTING.md](../../CONTRIBUTING.md)를 읽어 주세요.

요약:

- **C++20 표준 준수** — 공개 헤더에 컴파일러별 확장을 사용하지 않음
- **Google C++ 스타일 가이드** 명명 및 서식
- 새로운 기능이나 버그 수정마다 `uts/`에 **단위 테스트** 추가
- 공개 API에 **Doxygen 주석** 작성
- **RAII 및 스마트 포인터** — 소유 원시 포인터 사용 금지
- **코루틴 안전성** — `co_await` 객체를 완료까지 유지

---

## 라이선스

[MIT 라이선스](../../LICENSE)로 배포됩니다. 개인 및 상업적 용도로 무료입니다.
