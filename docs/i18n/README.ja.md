# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · 日本語 · [한국어](README.ko.md) · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> 高性能な C++20 イベントループフレームワーク —— スレッドセーフなメッセージ、タイマー、Promise、コルーチンを 1 つのモダンなライブラリに統合。

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework は、非同期タスクを効率的かつ安全に管理するために設計されたモダンなイベントループフレームワークです。マルチスレッド C++ アプリケーションにおいてメッセージ、タイマー、Promise、コルーチンを扱うための柔軟なアーキテクチャを提供します。

## 目次

- [機能](#機能)
- [アーキテクチャ](#アーキテクチャ)
- [API 概要](#api-概要)
- [例](#例)
- [ビルド](#ビルド)
- [テスト](#テスト)
- [パフォーマンス](#パフォーマンス)
- [コントリビュート](#コントリビュート)
- [ライセンス](#ライセンス)

## 機能

### コアコンポーネント

| コンポーネント     | 説明                               | 主な機能                                         |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | メインイベントループコーディネーター | スレッドセーフな投稿、コルーチン統合           |
| **EventQueue**      | 高性能イベントキュー               | 優先度処理、遅延実行、テンプレート               |
| **TimerManager**    | 精密なタイマー管理                 | ワンショット＆周期タイマー、マイクロ秒精度       |
| **Promise System**  | モダンな非同期パターン (JS A+)     | チェーン可能な継続、エラー処理                   |
| **Coroutines System** | C++20 コルーチン統合             | 自然な async/await 構文、中断/再開               |
| **Handler Pattern** | メッセージベースの通信             | Android スタイルのメッセージング、柔軟なディスパッチ |
| **CPU Task Executor** | CPU 密集型タスクの分離           | タイムアウト保護                                 |

### 高度な機能

- **C++20 コルーチン対応**：awaitWork、awaitPost、awaitDelay を備えたネイティブな co_await 統合
- **デュアル非同期パラダイム**：用途に応じて Promise チェーンとコルーチンの両方を提供
- **非同期タスク管理**：future 付きの関数投稿、遅延実行、Promise ベースのワークフロー
- **高精度タイマー**：マイクロ秒精度、chrono デュレーション対応、RAII タイマー管理
- **スレッドセーフな操作**：ロックフリーキュー、アトミック操作、安全なスレッド間通信
- **CPU 密集型タスクの分離**：集中的な演算のための専用 CPU タスクスレッド
- **Android スタイルのメッセージング**：構造化通信のための馴染みやすい Handler/Message パターン
- **モダン C++ 設計**：C++20 の機能、RAII 原則、スマートポインタ管理

## アーキテクチャ

### システム概要

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### コルーチンを備えたスレッドモデル

```
メインスレッド           イベントループスレッド        CPU 密集型タスクスレッド
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ タスクを処理              │
     │ co_await awaitWork()     │ 委譲                      │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (コルーチンが中断)       │                           │ 実行
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ コルーチンを再開          │
     │ (コルーチンが再開)       │                           │
```

## API 概要

### 1. 関数の投稿と Promise

| カテゴリ           | API 名                          | 説明                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| 関数の投稿         | post(func, args...)             | 関数またはラムダをイベントループに投稿して即時実行します。結果取得用に `std::future` を返します。 |
|                    | postDelayed(delayMs, func, args...) | 関数またはラムダをイベントループに投稿し、指定した遅延（ミリ秒）後に実行します。 |
|                    | postWithTimeout(func, timeout_ms) | タイムアウト後に実行される関数を投稿します。キャンセル用に `Timer` オブジェクトを返します。 |
| Promise            | createPromise<T>()              | 型 `T` の手動 Promise オブジェクトを作成します。任意のスレッドからの明示的な完了または拒否を可能にします。 |
|                    | postWork(func)                  | 専用ワーカースレッドで CPU 密集型関数を実行します。結果およびチェーンのために `Promise` を返します。 |
|                    | postWork(func, timeout)         | タイムアウト付きで CPU 密集型関数を実行します。関数が時間内に完了しない場合、Promise は拒否されます。 |
|                    | Promise::set_value(value)       | 値で Promise を完了し、チェーンされた継続をトリガーします。                        |
|                    | Promise::then(callback)         | Promise が完了したときに実行されるコールバックをチェーンします。型変換をサポートします。 |
|                    | Promise::catchError(callback)   | 例外で Promise が拒否されたときに実行されるエラーハンドラをチェーンします。          |

---

### 2. コルーチン (co_await)

| カテゴリ           | API 名                          | 説明                                                                                  |
|--------------------|---------------------------------|--------------------------------------------------------------------------------------|
| コルーチン作成     | Task<T> function_name()         | `Task<T>` を返すコルーチン関数を作成します。値を返すには `co_return` を使用します。       |
|                    | task.start()                    | コルーチンタスクの実行を開始します。タスク作成後に呼び出す必要があります。                    |
|                    | task.done()                     | コルーチンが実行を完了したかを確認します。                                                  |
| co_await 操作      | co_await awaitWork(func)        | バックグラウンドスレッドで CPU 密集型関数を実行します。完了までコルーチンを中断します。     |
|                    | co_await awaitPost(func)        | メインイベントループスレッドで関数を実行します。完了までコルーチンを中断します。          |
|                    | co_await awaitDelay(milliseconds) | 指定した時間だけコルーチンを中断します。ノンブロッキングな遅延操作です。              |
| エラー処理         | co_await を使った try/catch     | コルーチンで標準の C++ 例外処理を使用します。例外は自然に伝播します。        |

---

### 3. タイマーとタイマー制御

| カテゴリ      | API 名                  | 説明                                 |
|---------------|-------------------------|---------------------------------------------|
| タイマー      | addTimer(cb, delay)     | 指定した遅延（ミリ秒）後にコールバックを実行するワンショットタイマーを作成します。   |
|               | addPeriodicTimer(cb, interval) | 指定した間隔（ミリ秒）でコールバックを繰り返し実行する周期タイマーを作成します。 |
| タイマー制御  | Timer::cancel()         | タイマーをキャンセルし、以降のコールバックを防ぎます。                                  |
|               | Timer::isActive()       | タイマーが現在アクティブで、キャンセルされていないかを確認します。                        |
|               | Timer::restart(delay)   | 新しい遅延でワンショットタイマーを再起動します。                                       |

---

### 4. メッセージと Handler

| カテゴリ           | API 名                    | 説明                                |
|--------------------|--------------------------|--------------------------------------------|
| メッセージ作成     | obtainMessage()           | 空のメッセージオブジェクトを作成します。            |
|                    | obtainMessage(what, ...)  | 型コードと任意の引数を持つメッセージを作成します。 |
| メッセージ送信     | sendMessage(msg)          | ハンドラによる即時処理のためにメッセージを送信します。   |
|                    | sendMessageDelayed(msg, delay) | 指定した遅延（ミリ秒）後にメッセージをハンドラへ送信します。 |
| メッセージ管理     | hasMessages(what)         | 指定した型の保留中メッセージがあるかを確認します。       |
|                    | removeMessages(what)      | キューから指定した型のすべてのメッセージを削除します。        |
| 処理               | dispatchMessage(msg)      | 処理のためにメッセージをハンドラへディスパッチします。          |
|                    | handleMessage(msg)        | メッセージを処理するためにハンドラでこのメソッドをオーバーライドします。  |

---

## 例

### 1. 関数の投稿と Promise

**エラー処理付きのチェーン非同期ワークフロー：**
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

### 2. コルーチン (co_await)

**自然な構文による逐次非同期操作：**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // 取得したデータをシミュレート
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // バックグラウンドスレッドでデータを取得
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // 少し待機
        co_await looper->awaitDelay(200);
        
        // メインスレッドで処理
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
    
    // 完了を待機
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**コルーチンによるエラー処理：**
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
        
        // 復旧操作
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

### 3. タイマーとタイマー制御

**動的な再起動とキャンセルを備えた周期タイマー：**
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

### 4. メッセージと Handler

**メッセージディスパッチと遅延メッセージングを備えたカスタムハンドラ：**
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

### 5. 組み合わせ例：コルーチン＋タイマー＋Promise

**コルーチンと Promise の両方を使ったワークフロー：**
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
    
    // タイマーの遅延を待機
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Promise システムでデータを取得
    auto promise = looper->postWork(fetchData);
    
    // Promise をコルーチン互換の結果に変換
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Promise の完了を待機
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // メインスレッドで最終処理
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

## 比較：Promise とコルーチン

| 側面                | Promise                          | コルーチン                      |
|---------------------|----------------------------------|---------------------------------|
| **構文**            | `.then()` によるコールバックチェーン | `co_await` による逐次記述     |
| **エラー処理**      | `.catchError()` コールバック     | 標準の `try/catch`              |
| **可読性**          | ネストしやすくなる               | 同期コードのように線形          |
| **デバッグ**        | コールバックスタックで難しくなる | 自然なデバッグフロー            |
| **パフォーマンス**  | オーバーヘッドが低い             | わずかなコルーチンオーバーヘッド |
| **ユースケース**    | 単純な非同期チェーン             | 複雑な非同期ワークフロー        |

---

## ビルド

### 要件

- **C++20 対応コンパイラ**（GCC 10+、Clang 10+、MSVC 2019+）
- **CMake 3.12+**
- **コルーチン対応**：`-fcoroutines`（GCC）または `-fcoroutines-ts`（Clang）
- **任意**：ドキュメント用の Doxygen

### ビルド手順

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**コルーチン対応のため、コンパイラフラグを確認してください：**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## テスト

```bash
cd build
make test
ctest --verbose
```

**コルーチン専用テスト：**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## パフォーマンス

| 操作             | スループット | レイテンシ | メモリ           |
|------------------|--------------|------------|------------------|
| タスク投稿       | 1M ops/sec   | < 1μs      | 64 bytes/task    |
| タイマー作成     | 100K/sec     | < 10μs     | 128 bytes/timer  |
| Promise チェーン | 500K/sec     | < 5μs      | 256 bytes/chain  |
| コルーチンタスク | 400K/sec     | < 8μs      | 512 bytes/task   |
| メッセージ送信   | 2M ops/sec   | < 0.5μs    | 32 bytes/msg     |

---

## コントリビュート

コントリビューションを歓迎します！プルリクエストを作成する前に、ワークフロー、コーディング規約、ビルドとテストの方法について [CONTRIBUTING.md](../../CONTRIBUTING.md) をお読みください。

要約すると：

- **C++20 標準への準拠** —— パブリックヘッダにコンパイラ固有の拡張を使用しない
- **Google C++ スタイルガイド** の命名とフォーマット
- 新しい機能やバグ修正ごとに `uts/` に **ユニットテスト** を追加
- パブリック API には **Doxygen コメント** を記述
- **RAII とスマートポインタ** —— 所有権を持つ生ポインタは使用しない
- **コルーチン安全性** —— `co_await` オブジェクトを完了まで生存させる

---

## ライセンス

[MIT ライセンス](../../LICENSE) の下でリリースされています。個人利用・商用利用ともに無料です。
