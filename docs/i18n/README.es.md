# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · Español · [Tiếng Việt](README.vi.md)

> Un framework de bucle de eventos C++20 de alto rendimiento — mensajes seguros para hilos, temporizadores, promesas y corrutinas en una sola biblioteca moderna.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework es un framework de bucle de eventos moderno diseñado para gestionar tareas asincrónicas de forma eficiente y segura. Proporciona una arquitectura flexible para manejar mensajes, temporizadores, promesas y corrutinas en aplicaciones C++ multihilo.

## Tabla de contenidos

- [Características](#características)
- [Arquitectura](#arquitectura)
- [Descripción general de la API](#descripción-general-de-la-api)
- [Ejemplos](#ejemplos)
- [Compilación](#compilación)
- [Pruebas](#pruebas)
- [Rendimiento](#rendimiento)
- [Contribución](#contribución)
- [Licencia](#licencia)

## Características

### Componentes principales

| Componente          | Descripción                        | Características clave                            |
|---------------------|------------------------------------|-------------------------------------------------|
| **EventLoop**        | Coordinador principal del bucle de eventos | Publicación segura para hilos, integración de corrutinas |
| **EventQueue**      | Cola de eventos de alto rendimiento | Manejo de prioridades, ejecución diferida, plantillas |
| **TimerManager**    | Gestión precisa de temporizadores  | Temporizadores únicos y periódicos, precisión de microsegundos |
| **Promise System**  | Patrón asincrónico moderno (JS A+) | Continuaciones encadenables, manejo de errores   |
| **Coroutines System** | Integración de corrutinas C++20  | Sintaxis natural async/await, suspender/reanudar |
| **Handler Pattern** | Comunicación basada en mensajes    | Mensajería estilo Android, despacho flexible     |
| **CPU Task Executor** | Aislamiento de tareas intensivas de CPU | Protección por tiempo de espera             |

### Características avanzadas

- **Soporte de corrutinas C++20**: integración nativa de co_await con awaitWork, awaitPost, awaitDelay
- **Doble paradigma asincrónico**: cadenas de Promise y corrutinas para diferentes casos de uso
- **Gestión de tareas asincrónicas**: publicación de funciones con futures, ejecución diferida, flujos basados en promesas
- **Temporizadores de alta precisión**: precisión de microsegundos, soporte de chrono duration, gestión RAII de temporizadores
- **Operaciones seguras para hilos**: colas sin bloqueos, operaciones atómicas, comunicación segura entre hilos
- **Aislamiento de tareas intensivas de CPU**: hilo dedicado a tareas intensivas de CPU para operaciones exigentes
- **Mensajería estilo Android**: patrón Handler/Message familiar para comunicación estructurada
- **Diseño C++ moderno**: características C++20, principios RAII, gestión con punteros inteligentes

## Arquitectura

### Descripción general del sistema

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### Modelo de hilos con corrutinas

```
Hilo principal          Hilo del bucle de eventos    Hilo de tareas intensivas de CPU
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ procesar tareas           │
     │ co_await awaitWork()     │ delegar                   │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (corrutina suspendida)   │                           │ ejecutar
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ reanudar corrutina        │
     │ (corrutina reanudada)    │                           │
```

## Descripción general de la API

### 1. Publicación de funciones y Promise

| Categoría          | Nombre de la API                | Descripción                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Publicación de funciones | post(func, args...)       | Publica una función o lambda en el bucle de eventos para su ejecución inmediata. Devuelve un `std::future` para obtener el resultado. |
|                    | postDelayed(delayMs, func, args...) | Publica una función o lambda en el bucle de eventos para ejecutarse tras un retraso especificado en milisegundos. |
|                    | postWithTimeout(func, timeout_ms) | Publica una función para ejecutarse tras un tiempo de espera. Devuelve un objeto `Timer` para su cancelación. |
| Promise            | createPromise<T>()              | Crea un objeto promise manual de tipo `T`. Permite el cumplimiento o rechazo explícito desde cualquier hilo. |
|                    | postWork(func)                  | Ejecuta una función intensiva de CPU en un hilo de trabajo dedicado. Devuelve una `Promise` para el resultado y el encadenamiento. |
|                    | postWork(func, timeout)         | Ejecuta una función intensiva de CPU con un tiempo de espera. Si la función no se completa a tiempo, la promesa se rechaza. |
|                    | Promise::set_value(value)       | Cumple una promesa con un valor, activando cualquier continuación encadenada.               |
|                    | Promise::then(callback)         | Encadena un callback para ejecutarse cuando la promesa se cumple. Admite transformación de tipos. |
|                    | Promise::catchError(callback)   | Encadena un manejador de errores para ejecutarse si la promesa se rechaza con una excepción. |

---

### 2. Corrutinas (co_await)

| Categoría          | Nombre de la API                | Descripción                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Creación de corrutina | Task<T> function_name()      | Crea una función corrutina que devuelve `Task<T>`. Use `co_return` para devolver valores.   |
|                    | task.start()                    | Inicia la ejecución de una tarea corrutina. Debe llamarse después de crear la tarea.        |
|                    | task.done()                     | Comprueba si la corrutina ha completado su ejecución.                                       |
| Operaciones co_await | co_await awaitWork(func)      | Ejecuta una función intensiva de CPU en un hilo de fondo. Suspende la corrutina hasta completarse. |
|                    | co_await awaitPost(func)        | Ejecuta una función en el hilo principal del bucle de eventos. Suspende la corrutina hasta completarse. |
|                    | co_await awaitDelay(milliseconds) | Suspende la corrutina durante la duración especificada. Operación de retraso no bloqueante. |
| Manejo de errores  | try/catch con co_await          | Use el manejo estándar de excepciones de C++ con corrutinas. Las excepciones se propagan de forma natural. |

---

### 3. Temporizador y control de temporizadores

| Categoría     | Nombre de la API        | Descripción                                 |
|---------------|-------------------------|---------------------------------------------|
| Temporizador  | addTimer(cb, delay)     | Crea un temporizador de un solo disparo que ejecuta un callback tras un retraso especificado (ms). |
|               | addPeriodicTimer(cb, interval) | Crea un temporizador periódico que ejecuta un callback repetidamente en el intervalo dado (ms). |
| Control de temporizadores | Timer::cancel() | Cancela el temporizador, evitando más callbacks.               |
|               | Timer::isActive()       | Comprueba si el temporizador está activo y no cancelado.                        |
|               | Timer::restart(delay)   | Reinicia un temporizador de un solo disparo con un nuevo retraso.                                       |

---

### 4. Mensaje y Handler

| Categoría          | Nombre de la API          | Descripción                                |
|--------------------|--------------------------|--------------------------------------------|
| Creación de mensaje | obtainMessage()         | Crea un objeto de mensaje vacío.            |
|                    | obtainMessage(what, ...)  | Crea un mensaje con un código de tipo y argumentos opcionales. |
| Envío de mensaje   | sendMessage(msg)          | Envía un mensaje para su procesamiento inmediato por el handler.   |
|                    | sendMessageDelayed(msg, delay) | Envía un mensaje al handler tras un retraso especificado (ms). |
| Gestión de mensajes | hasMessages(what)        | Comprueba si hay mensajes pendientes de un tipo determinado.       |
|                    | removeMessages(what)      | Elimina todos los mensajes de un tipo determinado de la cola.        |
| Procesamiento      | dispatchMessage(msg)      | Despacha un mensaje al handler para su procesamiento.          |
|                    | handleMessage(msg)        | Sobrescriba este método en su handler para procesar mensajes.  |

---

## Ejemplos

### 1. Publicación de funciones y Promise

**Flujo de trabajo asincrónico encadenado con manejo de errores:**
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

### 2. Corrutinas (co_await)

**Operaciones asincrónicas secuenciales con sintaxis natural:**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // Simular datos obtenidos
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // Obtener datos en un hilo de fondo
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // Esperar un poco
        co_await looper->awaitDelay(200);
        
        // Procesar en el hilo principal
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
    
    // Esperar a que finalice
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**Manejo de errores con corrutinas:**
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
        
        // Operación de recuperación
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

### 3. Temporizador y control de temporizadores

**Temporizador periódico con reinicio dinámico y cancelación:**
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

### 4. Mensaje y Handler

**Handler personalizado con despacho de mensajes y mensajería diferida:**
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

### 5. Ejemplo combinado: corrutinas con temporizador y Promise

**Flujo de trabajo usando tanto corrutinas como promesas:**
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
    
    // Esperar el retraso del temporizador
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Obtener datos usando el sistema Promise
    auto promise = looper->postWork(fetchData);
    
    // Convertir la promesa en un resultado compatible con corrutinas
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Esperar a que la promesa se complete
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // Procesamiento final en el hilo principal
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

## Comparación: Promesas vs Corrutinas

| Aspecto             | Promesas                        | Corrutinas                      |
|---------------------|---------------------------------|---------------------------------|
| **Sintaxis**        | Cadenas de callbacks con `.then()` | Secuencial con `co_await`    |
| **Manejo de errores** | Callbacks `.catchError()`     | `try/catch` estándar            |
| **Legibilidad**     | Puede volverse anidado          | Lineal, como código síncrono    |
| **Depuración**      | Más difícil con pilas de callbacks | Flujo de depuración natural  |
| **Rendimiento**     | Menor sobrecarga                | Ligera sobrecarga de corrutina  |
| **Caso de uso**     | Cadenas asincrónicas simples    | Flujos de trabajo asincrónicos complejos |

---

## Compilación

### Requisitos

- **Compilador compatible con C++20** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **Soporte de corrutinas**: `-fcoroutines` (GCC) o `-fcoroutines-ts` (Clang)
- **Opcional**: Doxygen para documentación

### Instrucciones de compilación

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**Para el soporte de corrutinas, asegúrese de los indicadores del compilador:**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## Pruebas

```bash
cd build
make test
ctest --verbose
```

**Pruebas específicas de corrutinas:**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## Rendimiento

| Operación        | Rendimiento | Latencia | Memoria          |
|------------------|-------------|----------|------------------|
| Publicación de tareas | 1M ops/sec | < 1μs | 64 bytes/task    |
| Creación de temporizador | 100K/sec | < 10μs | 128 bytes/timer  |
| Cadena de promesas | 500K/sec  | < 5μs    | 256 bytes/chain  |
| Tarea de corrutina | 400K/sec  | < 8μs    | 512 bytes/task   |
| Envío de mensaje | 2M ops/sec  | < 0.5μs  | 32 bytes/msg     |

---

## Contribución

¡Las contribuciones son bienvenidas! Lea [CONTRIBUTING.md](../../CONTRIBUTING.md) para conocer el flujo de trabajo, las convenciones de código y cómo compilar y probar antes de abrir una pull request.

En resumen:

- **Cumplimiento del estándar C++20** — sin extensiones específicas del compilador en los encabezados públicos
- Nomenclatura y formato de la **Google C++ Style Guide**
- **Pruebas unitarias** en `uts/` para cada nueva característica o corrección de errores
- **Comentarios Doxygen** para las API públicas
- **RAII y punteros inteligentes** — sin punteros sin procesar con propiedad
- **Seguridad de corrutinas** — mantenga los objetos `co_await` vivos hasta su finalización

---

## Licencia

Publicado bajo la [Licencia MIT](../../LICENSE). Gratis para uso personal y comercial.
