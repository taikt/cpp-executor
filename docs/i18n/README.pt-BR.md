# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · Português (BR) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> Um framework de event loop C++20 de alto desempenho — mensagens thread-safe, timers, promises e corrotinas em uma única biblioteca moderna.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

O Executor Framework é um framework de event loop moderno projetado para gerenciar tarefas assíncronas de forma eficiente e segura. Ele fornece uma arquitetura flexível para lidar com mensagens, timers, promises e corrotinas em aplicações C++ multithread.

## Índice

- [Recursos](#recursos)
- [Arquitetura](#arquitetura)
- [Visão geral da API](#visão-geral-da-api)
- [Exemplos](#exemplos)
- [Compilação](#compilação)
- [Testes](#testes)
- [Desempenho](#desempenho)
- [Contribuição](#contribuição)
- [Licença](#licença)

## Recursos

### Componentes principais

| Componente          | Descrição                          | Principais recursos                              |
|---------------------|------------------------------------|--------------------------------------------------|
| **EventLoop**        | Coordenador principal do event loop | Envio thread-safe, integração com corrotinas   |
| **EventQueue**      | Fila de eventos de alto desempenho | Tratamento de prioridades, execução adiada, templates |
| **TimerManager**    | Gerenciamento preciso de timers    | Timers únicos e periódicos, precisão de microssegundos |
| **Promise System**  | Padrão assíncrono moderno (JS A+)  | Continuações encadeáveis, tratamento de erros   |
| **Coroutines System** | Integração com corrotinas C++20  | Sintaxe natural async/await, suspender/retomar  |
| **Handler Pattern** | Comunicação baseada em mensagens   | Mensageria estilo Android, despacho flexível    |
| **CPU Task Executor** | Isolamento de tarefas CPU-bound  | Proteção por timeout                            |

### Recursos avançados

- **Suporte a corrotinas C++20**: integração nativa de co_await com awaitWork, awaitPost, awaitDelay
- **Duplo paradigma assíncrono**: tanto cadeias de Promise quanto corrotinas para diferentes casos de uso
- **Gerenciamento de tarefas assíncronas**: envio de funções com futures, execução adiada, fluxos baseados em promise
- **Timers de alta precisão**: precisão de microssegundos, suporte a chrono duration, gerenciamento RAII de timers
- **Operações thread-safe**: filas lock-free, operações atômicas, comunicação segura entre threads
- **Isolamento de tarefas CPU-bound**: thread dedicada a tarefas CPU-bound para operações intensivas
- **Mensageria estilo Android**: padrão familiar Handler/Message para comunicação estruturada
- **Design C++ moderno**: recursos C++20, princípios RAII, gerenciamento com smart pointers

## Arquitetura

### Visão geral do sistema

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### Modelo de threads com corrotinas

```
Thread principal         Thread do event loop      Thread de tarefas CPU-bound
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ processar tarefas         │
     │ co_await awaitWork()     │ delegar                   │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (corrotina suspensa)     │                           │ executar
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ retomar corrotina         │
     │ (corrotina retomada)     │                           │
```

## Visão geral da API

### 1. Envio de funções e Promise

| Categoria          | Nome da API                     | Descrição                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Envio de funções   | post(func, args...)             | Envia uma função ou lambda ao event loop para execução imediata. Retorna um `std::future` para recuperar o resultado. |
|                    | postDelayed(delayMs, func, args...) | Envia uma função ou lambda ao event loop para ser executado após um atraso especificado em milissegundos. |
|                    | postWithTimeout(func, timeout_ms) | Envia uma função a ser executada após um timeout. Retorna um objeto `Timer` para cancelamento. |
| Promise            | createPromise<T>()              | Cria um objeto promise manual do tipo `T`. Permite cumprimento ou rejeição explícita a partir de qualquer thread. |
|                    | postWork(func)                  | Executa uma função CPU-bound em uma thread de trabalho dedicada. Retorna uma `Promise` para resultado e encadeamento. |
|                    | postWork(func, timeout)         | Executa uma função CPU-bound com timeout. Se a função não concluir a tempo, a promise é rejeitada. |
|                    | Promise::set_value(value)       | Cumpre uma promise com um valor, disparando quaisquer continuações encadeadas.           |
|                    | Promise::then(callback)         | Encadeia um callback a ser executado quando a promise for cumprida. Suporta transformação de tipo. |
|                    | Promise::catchError(callback)   | Encadeia um manipulador de erro a ser executado se a promise for rejeitada com uma exceção. |

---

### 2. Corrotinas (co_await)

| Categoria          | Nome da API                     | Descrição                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Criação de corrotina | Task<T> function_name()       | Cria uma função corrotina que retorna `Task<T>`. Use `co_return` para retornar valores.    |
|                    | task.start()                    | Inicia a execução de uma tarefa corrotina. Deve ser chamado após a criação da tarefa.       |
|                    | task.done()                     | Verifica se a corrotina concluiu a execução.                                                |
| Operações co_await | co_await awaitWork(func)        | Executa uma função CPU-bound em thread em segundo plano. Suspende a corrotina até a conclusão. |
|                    | co_await awaitPost(func)        | Executa uma função na thread principal do event loop. Suspende a corrotina até a conclusão. |
|                    | co_await awaitDelay(milliseconds) | Suspende a corrotina pelo tempo especificado. Operação de atraso não bloqueante.         |
| Tratamento de erros | try/catch com co_await         | Use o tratamento padrão de exceções C++ com corrotinas. As exceções se propagam naturalmente. |

---

### 3. Timer e controle de timers

| Categoria     | Nome da API             | Descrição                                 |
|---------------|-------------------------|---------------------------------------------|
| Timer         | addTimer(cb, delay)     | Cria um timer único que executa um callback após um atraso especificado (ms).   |
|               | addPeriodicTimer(cb, interval) | Cria um timer periódico que executa um callback repetidamente no intervalo informado (ms). |
| Controle de timers | Timer::cancel()    | Cancela o timer, impedindo callbacks adicionais.                                  |
|               | Timer::isActive()       | Verifica se o timer está ativo e não cancelado.                        |
|               | Timer::restart(delay)   | Reinicia um timer único com um novo atraso.                                       |

---

### 4. Mensagem e Handler

| Categoria          | Nome da API               | Descrição                                |
|--------------------|--------------------------|--------------------------------------------|
| Criação de mensagem | obtainMessage()         | Cria um objeto de mensagem vazio.          |
|                    | obtainMessage(what, ...)  | Cria uma mensagem com um código de tipo e argumentos opcionais. |
| Envio de mensagem  | sendMessage(msg)          | Envia uma mensagem para processamento imediato pelo handler.   |
|                    | sendMessageDelayed(msg, delay) | Envia uma mensagem ao handler após um atraso especificado (ms). |
| Gerenciamento de mensagens | hasMessages(what) | Verifica se há mensagens pendentes de um determinado tipo.       |
|                    | removeMessages(what)      | Remove todas as mensagens de um determinado tipo da fila.        |
| Processamento      | dispatchMessage(msg)      | Despacha uma mensagem ao handler para processamento.          |
|                    | handleMessage(msg)        | Sobrescreva este método no seu handler para processar mensagens.  |

---

## Exemplos

### 1. Envio de funções e Promise

**Fluxo assíncrono encadeado com tratamento de erros:**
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

### 2. Corrotinas (co_await)

**Operações assíncronas sequenciais com sintaxe natural:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // Simular dados obtidos
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // Buscar dados em thread em segundo plano
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // Aguardar um pouco
        co_await looper->awaitDelay(200);
        
        // Processar na thread principal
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
    
    // Aguardar a conclusão
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**Tratamento de erros com corrotinas:**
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
        
        // Operação de recuperação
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

### 3. Timer e controle de timers

**Timer periódico com reinício dinâmico e cancelamento:**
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

### 4. Mensagem e Handler

**Handler personalizado com despacho de mensagens e mensagens adiadas:**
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

### 5. Exemplo combinado: corrotinas com timer e Promise

**Fluxo usando tanto corrotinas quanto promises:**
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
    
    // Aguardar o atraso do timer
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Buscar dados usando o sistema Promise
    auto promise = looper->postWork(fetchData);
    
    // Converter promise em resultado compatível com corrotinas
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Aguardar a conclusão da promise
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // Processamento final na thread principal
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

## Comparação: Promises vs Corrotinas

| Aspecto             | Promises                        | Corrotinas                      |
|---------------------|---------------------------------|---------------------------------|
| **Sintaxe**         | Cadeias de callbacks com `.then()` | Sequencial com `co_await`   |
| **Tratamento de erros** | Callbacks `.catchError()`   | `try/catch` padrão              |
| **Legibilidade**    | Pode ficar aninhado             | Linear, como código síncrono    |
| **Depuração**       | Mais difícil com pilhas de callback | Fluxo natural de depuração  |
| **Desempenho**      | Menor overhead                  | Leve overhead de corrotina      |
| **Caso de uso**     | Cadeias assíncronas simples     | Fluxos assíncronos complexos    |

---

## Compilação

### Requisitos

- **Compilador compatível com C++20** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **Suporte a corrotinas**: `-fcoroutines` (GCC) ou `-fcoroutines-ts` (Clang)
- **Opcional**: Doxygen para documentação

### Instruções de compilação

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**Para suporte a corrotinas, verifique as flags do compilador:**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## Testes

```bash
cd build
make test
ctest --verbose
```

**Testes específicos de corrotinas:**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## Desempenho

| Operação         | Vazão      | Latência | Memória          |
|------------------|------------|----------|------------------|
| Envio de tarefas | 1M ops/sec | < 1μs    | 64 bytes/task    |
| Criação de timer | 100K/sec   | < 10μs   | 128 bytes/timer  |
| Cadeia de promises | 500K/sec | < 5μs    | 256 bytes/chain  |
| Tarefa corrotina | 400K/sec   | < 8μs    | 512 bytes/task   |
| Envio de mensagem | 2M ops/sec | < 0.5μs | 32 bytes/msg     |

---

## Contribuição

Contribuições são bem-vindas! Leia o [CONTRIBUTING.md](../../CONTRIBUTING.md) para o fluxo de trabalho, convenções de código e como compilar e testar antes de abrir um pull request.

Em resumo:

- **Conformidade com o padrão C++20** — sem extensões específicas de compilador em cabeçalhos públicos
- Nomenclatura e formatação do **Google C++ Style Guide**
- **Testes unitários** em `uts/` para cada novo recurso ou correção de bug
- **Comentários Doxygen** para APIs públicas
- **RAII e smart pointers** — sem ponteiros brutos proprietários
- **Segurança de corrotinas** — mantenha os objetos `co_await` vivos até a conclusão

---

## Licença

Publicado sob a [Licença MIT](../../LICENSE). Gratuito para uso pessoal e comercial.
