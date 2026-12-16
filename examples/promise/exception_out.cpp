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
#include <vector>
#include <stdexcept>
using namespace executor;

Promise<int> fetchData(std::shared_ptr<EventLoop> looper) {
    auto promise = looper->createPromise<int>();
    looper->post([promise]() mutable {
        std::cout << "Start fetching..." << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
        promise.set_value(10);
    });
    return promise;
}

int main() {
    auto looper = std::make_shared<EventLoop>();

    fetchData(looper)
    .then(looper, [](int value) {
        std::cout << "Step 1: value = " << value << std::endl;
        std::vector<int> v = {1, 2, 3};
        int x = v.at(10); // Out-of-range access, automatically throws std::out_of_range
        std::cout << "Out of range value: " << x << std::endl;
        return x;
    })
    .then(looper, [](int value) {
        std::cout << "Step 2: value = " << value << std::endl;
        return value + 1;
    })
    .catchError(looper, [](std::exception_ptr ex) {
        try {
            if (ex) std::rethrow_exception(ex);
        } catch (const std::exception& e) {
            std::cout << "Caught exception: " << e.what() << std::endl;
        }
        return -1;
    });

    std::this_thread::sleep_for(std::chrono::seconds(1));
    return 0;
}