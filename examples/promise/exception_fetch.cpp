/*
Exceptions are caught in `.catchError` if:

- **The user explicitly throws** (e.g. `throw std::runtime_error("...")`)
- **C++ exceptions thrown automatically** by the standard library or functions using `throw` (e.g. `std::vector::at()` throws `std::out_of_range`, `std::stoi("abc")` throws `std::invalid_argument`, etc.)

**Not caught** are system errors such as:  
- Invalid memory access (null pointer, buffer overflow, ...)
- Integer division by zero
- Crash due to native code errors

These errors make the program stop immediately and are not propagated through the promise chain.

*/

#include "EventLoop.h"
#include "Promise.h"
#include <iostream>
#include <memory>
#include <thread>
#include <chrono>
#include <stdexcept>
using namespace executor;

// Function returning Promise<int>, which may throw an exception
Promise<int> fetchWithError(std::shared_ptr<EventLoop> looper, bool shouldThrow) {
    auto promise = looper->createPromise<int>();
    looper->post([promise, shouldThrow]() mutable {
        std::cout << "Start fetching..." << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
        if (shouldThrow) {
            promise.set_exception(std::make_exception_ptr(std::runtime_error("Error fetching data!")));
        } else {
            promise.set_value(42);
        }
    });
    return promise;
}

int main() {
    auto looper = std::make_shared<EventLoop>();

    fetchWithError(looper, /*shouldThrow=*/true)
    .then(looper, [](int value) {
        std::cout << "Received value: " << value << std::endl;
        return value * 2;
    })
    .catchError(looper, [](std::exception_ptr ex) {
        try {
            if (ex) std::rethrow_exception(ex);
        } catch (const std::exception& e) {
            std::cout << "Caught exception: " << e.what() << std::endl;
        }
        return -1;
    })
    .then(looper, [](int value) {
        std::cout << "Final value: " << value << std::endl;
        return 0;
    });

    std::this_thread::sleep_for(std::chrono::seconds(1));
    return 0;
}