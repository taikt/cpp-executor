#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <memory>
#include <thread>
#include <stdexcept>
#include <vector>

using namespace executor;

// 1. Abstract interface: data-fetching strategy
class IDataFetcher {
public:
    virtual ~IDataFetcher() = default;
    // May throw; do not use co_await here (runs in background)
    virtual int fetch() = 0;
};

// 2. Concrete implementation: simulates a slow task
class SlowDataFetcher : public IDataFetcher {
public:
    explicit SlowDataFetcher(int base) : base_(base) {}
    int fetch() override {
        std::cout << "[SlowDataFetcher] Start heavy work...\n";
        std::this_thread::sleep_for(std::chrono::milliseconds(400));
        // Simulate computation
        return base_ * 2 + 5;
    }
private:
    int base_;
};

// 3. Another implementation: may throw
class FragileFetcher : public IDataFetcher {
public:
    int fetch() override {
        std::cout << "[FragileFetcher] Attempting fetch...\n";
        std::this_thread::sleep_for(std::chrono::milliseconds(200));
        // Simulate a runtime error
        throw std::runtime_error("FragileFetcher: simulated failure");
    }
};

// 4. Async service: manages the strategy and exposes a coroutine API
class AsyncFetchService : public std::enable_shared_from_this<AsyncFetchService> {
public:
    AsyncFetchService(std::shared_ptr<EventLoop> looper,
                      std::shared_ptr<IDataFetcher> strategy)
        : looper_(std::move(looper)), strategy_(std::move(strategy)) {}

    void setStrategy(std::shared_ptr<IDataFetcher> strategy) {
        strategy_ = std::move(strategy);
    }

    // Coroutine that returns data
    Task<int> fetchOnce() {
        std::cout << "[AsyncFetchService] fetchOnce() begin\n";
        int value = 0;
        try {
            // co_await runs the component function (the lambda captures this & strategy)
            value = co_await looper_->awaitPost([self = shared_from_this()] {
                return self->strategy_->fetch();
            });
            std::cout << "[AsyncFetchService] fetchOnce() got value=" << value << "\n";
        } catch (const std::exception& ex) {
            std::cout << "[AsyncFetchService] fetchOnce() caught error: " << ex.what() << "\n";
            value = -1; // simple fallback
        }
        co_return value;
    }

    // Coroutine that runs multiple times and returns the sum
    Task<int> fetchAggregate(int times) {
        std::cout << "[AsyncFetchService] fetchAggregate(" << times << ") begin\n";
        int sum = 0;
        for (int i = 0; i < times; ++i) {
            int v = co_await fetchOnce(); // Call another coroutine (composition)
            if (v >= 0) {
                sum += v;
            } else {
                std::cout << "[AsyncFetchService] Skipping failed value at iteration " << i << "\n";
            }
        }
        std::cout << "[AsyncFetchService] fetchAggregate result=" << sum << "\n";
        co_return sum;
    }

    // Coroutine demonstrating dynamic strategy switching
    Task<void> demoSwitchStrategy() {
        std::cout << "[AsyncFetchService] demoSwitchStrategy begin\n";
        int first = co_await fetchOnce();
        std::cout << "[AsyncFetchService] First strategy result=" << first << "\n";

        std::cout << "[AsyncFetchService] Switching to FragileFetcher...\n";
        setStrategy(std::make_shared<FragileFetcher>());

        int second = co_await fetchOnce();
        std::cout << "[AsyncFetchService] Second strategy result=" << second << "\n";
        std::cout << "[AsyncFetchService] demoSwitchStrategy done\n";
    }

private:
    std::shared_ptr<EventLoop> looper_;
    std::shared_ptr<IDataFetcher> strategy_;
};

int main() {
    auto looper = std::make_shared<EventLoop>();

    // Initialize the service with the initial strategy
    auto service = std::make_shared<AsyncFetchService>(
        looper,
        std::make_shared<SlowDataFetcher>(10)
    );

    // Create the coroutines
    auto t1 = service->fetchOnce();
    auto t2 = service->fetchAggregate(3);
    auto t3 = service->demoSwitchStrategy();

    // Start (Task is lazy)
    t1.start();
    t2.start();
    t3.start();

    std::cout << "[main] Tasks started, waiting...\n";
    std::this_thread::sleep_for(std::chrono::seconds(3));

    std::cout << "[main] Exit.\n";
    return 0;
}