# Executor Framework

![Executor Framework](../assets/social-preview.png)

[English](../../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · Français · [Português (BR)](README.pt-BR.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [Español](README.es.md) · [Tiếng Việt](README.vi.md)

> Un framework de boucle d'événements C++20 haute performance — messages, timers, promesses et coroutines thread-safe dans une seule bibliothèque moderne.

[![Build Status](https://github.com/taikt/cpp-executor/actions/workflows/build.yml/badge.svg)](https://github.com/taikt/cpp-executor/actions/workflows/build.yml)
[![Documentation](https://github.com/taikt/cpp-executor/actions/workflows/docs.yml/badge.svg)](https://taikt.github.io/cpp-executor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](../../LICENSE)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-blue.svg)](https://en.cppreference.com/w/cpp/20)
[![CMake](https://img.shields.io/badge/CMake-3.12%2B-064f8c.svg)](https://cmake.org/)

Executor Framework est un framework de boucle d'événements moderne conçu pour gérer efficacement et en toute sécurité les tâches asynchrones. Il fournit une architecture flexible pour gérer les messages, les timers, les promesses et les coroutines dans des applications C++ multi-threads.

## Table des matières

- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Présentation de l'API](#présentation-de-lapi)
- [Exemples](#exemples)
- [Compilation](#compilation)
- [Tests](#tests)
- [Performances](#performances)
- [Contribution](#contribution)
- [Licence](#licence)

## Fonctionnalités

### Composants principaux

| Composant           | Description                        | Fonctionnalités clés                            |
|---------------------|------------------------------------|-------------------------------------------------|
| **EventLoop**        | Coordinateur principal de la boucle d'événements | Publication thread-safe, intégration des coroutines |
| **EventQueue**      | File d'événements haute performance | Gestion des priorités, exécution différée, templates |
| **TimerManager**    | Gestion précise des timers         | Timers ponctuels et périodiques, précision à la microseconde |
| **Promise System**  | Modèle asynchrone moderne (JS A+)  | Continuations chaînables, gestion des erreurs   |
| **Coroutines System** | Intégration des coroutines C++20 | Syntaxe naturelle async/await, suspension/reprise |
| **Handler Pattern** | Communication basée sur les messages | Messagerie de style Android, répartition flexible |
| **CPU Task Executor** | Isolation des tâches CPU-bound   | Protection par timeout                          |

### Fonctionnalités avancées

- **Support des coroutines C++20** : intégration native de co_await avec awaitWork, awaitPost, awaitDelay
- **Double paradigme asynchrone** : chaînes de promesses et coroutines selon les besoins
- **Gestion des tâches asynchrones** : publication de fonctions avec futures, exécution différée, workflows basés sur les promesses
- **Timers haute précision** : précision à la microseconde, support des durées chrono, gestion RAII des timers
- **Opérations thread-safe** : files lock-free, opérations atomiques, communication inter-threads sûre
- **Isolation des tâches CPU-bound** : thread dédié aux tâches CPU-bound pour les opérations intensives
- **Messagerie de style Android** : modèle Handler/Message familier pour une communication structurée
- **Conception C++ moderne** : fonctionnalités C++20, principes RAII, gestion par pointeurs intelligents

## Architecture

### Vue d'ensemble du système

<img src="../../system_overview.png" alt="System Overview" width="700"/>

### Modèle de threads avec coroutines

```
Thread principal         Thread de la boucle        Thread de tâches CPU-bound
     │                          │                           │
     │ post(normal_task)        │                           │
     ├─────────────────────────►│                           │
     │                          │ traiter les tâches        │
     │ co_await awaitWork()     │ déléguer                  │
     ├─────────────────────────►│ ─────────────────────────►│
     │ (coroutine suspendue)    │                           │ exécuter
     │                          │◄──────────────────────────┤
     │◄─────────────────────────┤ reprendre la coroutine    │
     │ (coroutine reprise)      │                           │
```

## Présentation de l'API

### 1. Publication de fonctions et Promise

| Catégorie          | Nom de l'API                    | Description                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Publication de fonctions | post(func, args...)       | Publie une fonction ou un lambda dans la boucle d'événements pour une exécution immédiate. Renvoie un `std::future` pour récupérer le résultat. |
|                    | postDelayed(delayMs, func, args...) | Publie une fonction ou un lambda dans la boucle d'événements pour une exécution après un délai spécifié en millisecondes. |
|                    | postWithTimeout(func, timeout_ms) | Publie une fonction à exécuter après un timeout. Renvoie un objet `Timer` pour l'annulation. |
| Promise            | createPromise<T>()              | Crée un objet promesse manuel de type `T`. Permet une résolution ou un rejet explicite depuis n'importe quel thread. |
|                    | postWork(func)                  | Exécute une fonction CPU-bound dans un thread de travail dédié. Renvoie une `Promise` pour le résultat et le chaînage. |
|                    | postWork(func, timeout)         | Exécute une fonction CPU-bound avec un timeout. Si la fonction ne se termine pas à temps, la promesse est rejetée. |
|                    | Promise::set_value(value)       | Résout une promesse avec une valeur, déclenchant toutes les continuations chaînées.        |
|                    | Promise::then(callback)         | Chaîne un callback à exécuter lorsque la promesse est résolue. Prend en charge la transformation de type. |
|                    | Promise::catchError(callback)   | Chaîne un gestionnaire d'erreurs à exécuter si la promesse est rejetée avec une exception. |

---

### 2. Coroutines (co_await)

| Catégorie          | Nom de l'API                    | Description                                                                                  |
|--------------------|---------------------------------|----------------------------------------------------------------------------------------------|
| Création de coroutine | Task<T> function_name()     | Crée une fonction coroutine qui renvoie `Task<T>`. Utilisez `co_return` pour renvoyer des valeurs. |
|                    | task.start()                    | Démarre l'exécution d'une tâche coroutine. Doit être appelé après la création de la tâche. |
|                    | task.done()                     | Vérifie si la coroutine a terminé son exécution.                                             |
| Opérations co_await| co_await awaitWork(func)        | Exécute une fonction CPU-bound sur un thread d'arrière-plan. Suspend la coroutine jusqu'à la fin. |
|                    | co_await awaitPost(func)        | Exécute une fonction sur le thread principal de la boucle d'événements. Suspend la coroutine jusqu'à la fin. |
|                    | co_await awaitDelay(milliseconds) | Suspend la coroutine pendant la durée spécifiée. Opération de délai non bloquante.         |
| Gestion des erreurs| try/catch avec co_await         | Utilise la gestion standard des exceptions C++ avec les coroutines. Les exceptions se propagent naturellement. |

---

### 3. Timer et contrôle des timers

| Catégorie     | Nom de l'API            | Description                                 |
|---------------|-------------------------|---------------------------------------------|
| Timer         | addTimer(cb, delay)     | Crée un timer ponctuel qui exécute un callback après un délai spécifié (ms).   |
|               | addPeriodicTimer(cb, interval) | Crée un timer périodique qui exécute un callback de manière répétée à l'intervalle donné (ms). |
| Contrôle des timers | Timer::cancel()   | Annule le timer, empêchant tout callback ultérieur.                                  |
|               | Timer::isActive()       | Vérifie si le timer est actif et non annulé.                        |
|               | Timer::restart(delay)   | Redémarre un timer ponctuel avec un nouveau délai.                                       |

---

### 4. Message et Handler

| Catégorie          | Nom de l'API              | Description                                |
|--------------------|--------------------------|--------------------------------------------|
| Création de message | obtainMessage()          | Crée un objet message vide.                |
|                    | obtainMessage(what, ...)  | Crée un message avec un code de type et des arguments optionnels. |
| Envoi de message   | sendMessage(msg)          | Envoie un message pour un traitement immédiat par le handler.   |
|                    | sendMessageDelayed(msg, delay) | Envoie un message au handler après un délai spécifié (ms). |
| Gestion des messages | hasMessages(what)       | Vérifie s'il existe des messages en attente d'un type donné.       |
|                    | removeMessages(what)      | Supprime tous les messages d'un type donné de la file.        |
| Traitement         | dispatchMessage(msg)      | Répartit un message vers le handler pour traitement.          |
|                    | handleMessage(msg)        | Surchargez cette méthode dans votre handler pour traiter les messages.  |

---

## Exemples

### 1. Publication de fonctions et Promise

**Workflow asynchrone chaîné avec gestion des erreurs :**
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

### 2. Coroutines (co_await)

**Opérations asynchrones séquentielles avec une syntaxe naturelle :**
```cpp
#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <stdexcept>
#include <thread>

using namespace executor;

int fetchUserData(int userId) {
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    return userId * 10; // Simuler les données récupérées
}

void processUserData(int data) {
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "Processed data: " << data << std::endl;
}

Task<void> userWorkflow(std::shared_ptr<EventLoop> looper, int userId) {
    try {
        std::cout << "Starting workflow for user " << userId << std::endl;
        
        // Récupérer les données sur un thread d'arrière-plan
        int userData = co_await looper->awaitWork([userId]() {
            return fetchUserData(userId);
        });
        
        std::cout << "User data fetched: " << userData << std::endl;
        
        // Attendre un peu
        co_await looper->awaitDelay(200);
        
        // Traiter sur le thread principal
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
    
    // Attendre la fin
    while (!task.done()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    
    return 0;
}
```

**Gestion des erreurs avec les coroutines :**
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
        
        // Opération de récupération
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

### 3. Timer et contrôle des timers

**Timer périodique avec redémarrage dynamique et annulation :**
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

### 4. Message et Handler

**Handler personnalisé avec répartition des messages et messagerie différée :**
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

### 5. Exemple combiné : coroutines avec timer et Promise

**Workflow utilisant à la fois les coroutines et les promesses :**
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
    
    // Attendre le délai du timer
    co_await looper->awaitDelay(200);
    
    std::cout << "Timer triggered, starting data fetch..." << std::endl;
    
    // Récupérer les données avec le système Promise
    auto promise = looper->postWork(fetchData);
    
    // Convertir la promesse en résultat compatible avec les coroutines
    int result = co_await looper->awaitWork([promise]() mutable {
        return promise.get(); // Attendre la fin de la promesse
    });
    
    std::cout << "Data received: " << result << std::endl;
    
    // Traitement final sur le thread principal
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

## Comparaison : Promesses vs Coroutines

| Aspect              | Promesses                       | Coroutines                      |
|---------------------|---------------------------------|---------------------------------|
| **Syntaxe**         | Chaînes de callbacks avec `.then()` | Séquentiel avec `co_await`  |
| **Gestion des erreurs** | Callbacks `.catchError()`   | `try/catch` standard            |
| **Lisibilité**      | Peut devenir imbriqué           | Linéaire, comme du code synchrone |
| **Débogage**        | Plus difficile avec les piles de callbacks | Flux de débogage naturel |
| **Performance**     | Overhead plus faible            | Léger overhead des coroutines   |
| **Cas d'usage**     | Chaînes asynchrones simples     | Workflows asynchrones complexes |

---

## Compilation

### Prérequis

- **Compilateur compatible C++20** (GCC 10+, Clang 10+, MSVC 2019+)
- **CMake 3.12+**
- **Support des coroutines** : `-fcoroutines` (GCC) ou `-fcoroutines-ts` (Clang)
- **Optionnel** : Doxygen pour la documentation

### Instructions de compilation

```bash
git clone https://github.com/taikt/cpp-executor.git
cd executor
mkdir build && cd build
cmake -DCMAKE_CXX_STANDARD=20 ..
make -j$(nproc)
make test
sudo make install
```

**Pour le support des coroutines, assurez-vous des flags du compilateur :**
```cmake
target_compile_options(your_target PRIVATE -fcoroutines -std=c++20)
```

---

## Tests

```bash
cd build
make test
ctest --verbose
```

**Tests spécifiques aux coroutines :**
```bash
./examples/co_await_example
./examples/fetch_coawait  
./examples/coawait_simple
```

---

## Performances

| Opération        | Débit      | Latence | Mémoire          |
|------------------|------------|---------|------------------|
| Publication de tâches | 1M ops/sec | < 1μs   | 64 bytes/task    |
| Création de timer | 100K/sec  | < 10μs  | 128 bytes/timer  |
| Chaîne de promesses | 500K/sec | < 5μs   | 256 bytes/chain  |
| Tâche coroutine  | 400K/sec   | < 8μs   | 512 bytes/task   |
| Envoi de message | 2M ops/sec | < 0.5μs | 32 bytes/msg     |

---

## Contribution

Les contributions sont les bienvenues ! Veuillez lire [CONTRIBUTING.md](../../CONTRIBUTING.md) pour le workflow, les conventions de codage et comment compiler et tester avant d'ouvrir une pull request.

En résumé :

- **Conformité au standard C++20** — pas d'extensions spécifiques au compilateur dans les en-têtes publics
- Nommage et formatage selon le **Google C++ Style Guide**
- **Tests unitaires** dans `uts/` pour chaque nouvelle fonctionnalité ou correction de bug
- **Commentaires Doxygen** pour les API publiques
- **RAII et pointeurs intelligents** — pas de pointeurs bruts propriétaires
- **Sûreté des coroutines** — gardez les objets `co_await` en vie jusqu'à leur achèvement

---

## Licence

Publié sous la [licence MIT](../../LICENSE). Gratuit pour un usage personnel et commercial.
